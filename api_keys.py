"""PostgreSQL-backed ITKODERS AI API-key management."""
import hashlib
import hmac
import os
import secrets
from datetime import datetime, timezone

import psycopg

def _connect():
    # Render PostgreSQL ulanmasi; DATABASE_URL Render SQL bazasiga bog'lanadi.
    dsn = (os.getenv("DATABASE_URL") or os.getenv("RENDER_DATABASE_URL") or "").strip()
    if not dsn:
        raise RuntimeError("Render PostgreSQL ulanmasi topilmadi. Render Environment bo'limida Internal Database URL qiymatini DATABASE_URL ga ulang.")
    if dsn.startswith("postgres://"):
        dsn = "postgresql://" + dsn[len("postgres://"):]
    return psycopg.connect(dsn, connect_timeout=10)


def _init(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itkoders_api_keys (
            id BIGSERIAL PRIMARY KEY,
            owner TEXT NOT NULL,
            label TEXT NOT NULL DEFAULT 'API key',
            key_hash TEXT NOT NULL UNIQUE,
            key_prefix TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            revoked_at TIMESTAMPTZ,
            request_limit BIGINT NOT NULL DEFAULT 1000,
            requests_used BIGINT NOT NULL DEFAULT 0
        )
    """)

def database_status():
    with _connect() as conn:
        _init(conn)
        conn.execute("SELECT 1")
    return True


def issue_api_key(owner, label="API key", request_limit=1000):
    if not owner or int(request_limit) < 1:
        raise ValueError("Egasi va musbat limit kerak.")
    raw = "itk_live_" + secrets.token_urlsafe(32)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    with _connect() as conn:
        _init(conn)
        conn.execute(
            "INSERT INTO itkoders_api_keys(owner,label,key_hash,key_prefix,request_limit) VALUES (%s,%s,%s,%s,%s)",
            (str(owner)[:160], str(label)[:100], digest, raw[:18], int(request_limit))
        )
    return raw

def authenticate_api_key(raw):
    if not raw or not raw.startswith("itk_live_"):
        return None
    digest = hashlib.sha256(raw.encode()).hexdigest()
    with _connect() as conn:
        _init(conn)
        row = conn.execute("""
            SELECT id, owner, request_limit, requests_used
            FROM itkoders_api_keys
            WHERE key_hash=%s AND revoked_at IS NULL
            FOR UPDATE
        """, (digest,)).fetchone()
        if not row:
            return None
        key_id, owner, limit_count, used = row
        if used >= limit_count:
            return None
        conn.execute("UPDATE itkoders_api_keys SET requests_used=requests_used+1 WHERE id=%s", (key_id,))
        return {"id": key_id, "owner": owner, "remaining": limit_count - used - 1}

def revoke_api_key(key_id):
    with _connect() as conn:
        _init(conn)
        cur = conn.execute(
            "UPDATE itkoders_api_keys SET revoked_at=NOW() WHERE id=%s AND revoked_at IS NULL",
            (int(key_id),)
        )
        return cur.rowcount > 0

def list_api_keys():
    with _connect() as conn:
        _init(conn)
        rows = conn.execute("""
            SELECT id,owner,label,key_prefix,created_at,revoked_at,request_limit,requests_used
            FROM itkoders_api_keys ORDER BY id DESC LIMIT 200
        """).fetchall()
    return [{
        "id": r[0], "owner": r[1], "label": r[2], "prefix": r[3],
        "created_at": r[4].isoformat() if r[4] else None,
        "revoked": bool(r[5]), "request_limit": r[6], "requests_used": r[7]
    } for r in rows]

def admin_key_valid(candidate):
    expected = os.getenv("ITKODERS_ADMIN_KEY", "")
    return bool(expected and candidate and hmac.compare_digest(expected, candidate))
