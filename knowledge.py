"""PostgreSQL-backed, admin-managed knowledge library for ITKODERS AI."""
import hashlib
import os
import re

import psycopg


def _connect():
    dsn = (os.getenv("DATABASE_URL") or os.getenv("RENDER_DATABASE_URL") or "").strip()
    if not dsn:
        raise RuntimeError("DATABASE_URL sozlanmagan.")
    if dsn.startswith("postgres://"):
        dsn = "postgresql://" + dsn[len("postgres://"):]
    return psycopg.connect(dsn, connect_timeout=10)


def _init(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itkoders_knowledge_documents (
            id BIGSERIAL PRIMARY KEY,
            title TEXT NOT NULL,
            source TEXT NOT NULL DEFAULT '',
            content_hash TEXT NOT NULL UNIQUE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itkoders_knowledge_chunks (
            id BIGSERIAL PRIMARY KEY,
            document_id BIGINT NOT NULL REFERENCES itkoders_knowledge_documents(id) ON DELETE CASCADE,
            chunk_index INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            UNIQUE(document_id, chunk_index)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS itkoders_knowledge_chunks_document_idx ON itkoders_knowledge_chunks(document_id)")


def _chunks(text, size=1200, overlap=160):
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    if not clean:
        return []
    result, start = [], 0
    while start < len(clean):
        end = min(start + size, len(clean))
        if end < len(clean):
            boundary = clean.rfind(" ", start + size // 2, end)
            if boundary > start:
                end = boundary
        piece = clean[start:end].strip()
        if piece:
            result.append(piece)
        if end >= len(clean):
            break
        start = max(end - overlap, start + 1)
    return result


def save_document(title, content, source=""):
    title = str(title or "").strip()[:240]
    content = str(content or "").strip()
    source = str(source or "").strip()[:500]
    if not title or len(content) < 20:
        raise ValueError("Hujjat nomi va kamida 20 belgili matn kerak.")
    if len(content) > 500_000:
        raise ValueError("Matn hajmi 500 000 belgidan oshmasin.")
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    pieces = _chunks(content)
    with _connect() as conn:
        _init(conn)
        row = conn.execute("""
            INSERT INTO itkoders_knowledge_documents(title,source,content_hash)
            VALUES (%s,%s,%s)
            ON CONFLICT(content_hash) DO UPDATE
              SET title=EXCLUDED.title, source=EXCLUDED.source, updated_at=NOW()
            RETURNING id
        """, (title, source, digest)).fetchone()
        doc_id = row[0]
        conn.execute("DELETE FROM itkoders_knowledge_chunks WHERE document_id=%s", (doc_id,))
        conn.executemany(
            "INSERT INTO itkoders_knowledge_chunks(document_id,chunk_index,content) VALUES (%s,%s,%s)",
            [(doc_id, i, piece) for i, piece in enumerate(pieces)]
        )
    return {"id": doc_id, "title": title, "chunks": len(pieces), "characters": len(content)}


def search_knowledge(query, limit=4):
    words = []
    for word in re.findall(r"[\w’']{3,}", (query or "").lower()):
        if word not in {"bilan", "uchun", "qanday", "nima", "qaysi", "haqida", "kerak", "yoki", "the", "and", "what", "how"} and word not in words:
            words.append(word)
    words = words[:10]
    if not words:
        return []
    clauses = " OR ".join(["c.content ILIKE %s" for _ in words] + ["d.title ILIKE %s"])
    params = ["%" + w + "%" for w in words] + ["%" + words[0] + "%"]
    with _connect() as conn:
        _init(conn)
        rows = conn.execute(f"""
            SELECT d.title,d.source,c.content
            FROM itkoders_knowledge_chunks c
            JOIN itkoders_knowledge_documents d ON d.id=c.document_id
            WHERE {clauses}
            ORDER BY d.updated_at DESC
            LIMIT 100
        """, params).fetchall()
    ranked = []
    for title, source, content in rows:
        lower = (title + " " + content).lower()
        score = sum(1 for word in words if word in lower)
        if score:
            ranked.append((score, title, source, content))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [
        {"title": title, "source": source, "content": content}
        for _, title, source, content in ranked[:max(1, min(int(limit), 8))]
    ]


def list_documents():
    with _connect() as conn:
        _init(conn)
        rows = conn.execute("""
            SELECT d.id,d.title,d.source,d.created_at,COUNT(c.id)
            FROM itkoders_knowledge_documents d
            LEFT JOIN itkoders_knowledge_chunks c ON c.document_id=d.id
            GROUP BY d.id ORDER BY d.updated_at DESC LIMIT 200
        """).fetchall()
    return [{
        "id": r[0], "title": r[1], "source": r[2],
        "created_at": r[3].isoformat() if r[3] else None, "chunks": r[4]
    } for r in rows]


def delete_document(document_id):
    with _connect() as conn:
        _init(conn)
        cur = conn.execute("DELETE FROM itkoders_knowledge_documents WHERE id=%s", (int(document_id),))
        return cur.rowcount > 0
