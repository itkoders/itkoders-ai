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
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itkoders_ai_feedback (
            id BIGSERIAL PRIMARY KEY, conversation_id TEXT NOT NULL DEFAULT '',
            question TEXT NOT NULL, answer TEXT NOT NULL,
            rating SMALLINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
            comment TEXT NOT NULL DEFAULT '', created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS itkoders_knowledge_suggestions (
            id BIGSERIAL PRIMARY KEY, title TEXT NOT NULL, source TEXT NOT NULL DEFAULT '',
            content TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending'
              CHECK (status IN ('pending','approved','rejected')),
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), reviewed_at TIMESTAMPTZ,
            reviewed_document_id BIGINT
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS itkoders_knowledge_suggestions_status_idx ON itkoders_knowledge_suggestions(status, created_at DESC)")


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
    query_norm = " ".join(words)
    for title, source, content in rows:
        title_norm = (title or "").lower()
        lower = (title_norm + " " + content).lower()
        score = sum(1 for word in words if word in lower)
        if query_norm and query_norm in lower:
            score += 5
        score += sum(2 for word in words if word in title_norm)
        if score:
            ranked.append((score, title, source, content))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [
        {"title": title, "source": source, "content": content, "relevance": score}
        for score, title, source, content in ranked[:max(1, min(int(limit), 8))]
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


def record_feedback(conversation_id, question, answer, rating, comment=""):
    question = str(question or "").strip()[:4000]
    answer = str(answer or "").strip()[:8000]
    comment = str(comment or "").strip()[:1500]
    rating = int(rating)
    if not question or not answer:
        raise ValueError("Savol va javob kerak.")
    if rating < 1 or rating > 5:
        raise ValueError("Baho 1 dan 5 gacha bo‘lishi kerak.")
    with _connect() as conn:
        _init(conn)
        row = conn.execute("""
            INSERT INTO itkoders_ai_feedback(conversation_id,question,answer,rating,comment)
            VALUES (%s,%s,%s,%s,%s) RETURNING id
        """, (str(conversation_id or "")[:120], question, answer, rating, comment)).fetchone()
    return {"id": row[0], "rating": rating}


def submit_suggestion(title, content, source=""):
    title = str(title or "").strip()[:240]
    content = str(content or "").strip()
    source = str(source or "").strip()[:500]
    if not title or len(content) < 30:
        raise ValueError("Sarlavha va kamida 30 belgili mazmun kerak.")
    if len(content) > 500_000:
        raise ValueError("Mazmun 500 000 belgidan oshmasin.")
    with _connect() as conn:
        _init(conn)
        row = conn.execute("""
            INSERT INTO itkoders_knowledge_suggestions(title,source,content)
            VALUES (%s,%s,%s) RETURNING id
        """, (title, source, content)).fetchone()
    return {"id": row[0], "title": title, "status": "pending"}


def list_suggestions(limit=100):
    with _connect() as conn:
        _init(conn)
        rows = conn.execute("""
            SELECT id,title,source,content,status,created_at
            FROM itkoders_knowledge_suggestions
            ORDER BY CASE status WHEN 'pending' THEN 0 ELSE 1 END, created_at DESC
            LIMIT %s
        """, (max(1, min(int(limit), 200)),)).fetchall()
    return [{
        "id": r[0], "title": r[1], "source": r[2],
        "content": r[3][:4000], "status": r[4],
        "created_at": r[5].isoformat() if r[5] else None
    } for r in rows]


def review_suggestion(suggestion_id, decision):
    decision = str(decision or "").lower()
    if decision not in ("approve", "reject"):
        raise ValueError("Qaror approve yoki reject bo‘lishi kerak.")
    with _connect() as conn:
        _init(conn)
        row = conn.execute("""
            SELECT title,source,content,status
            FROM itkoders_knowledge_suggestions WHERE id=%s
        """, (int(suggestion_id),)).fetchone()
    if not row or row[3] != "pending":
        return None
    document = None
    if decision == "approve":
        document = save_document(row[0], row[2], row[1])
    with _connect() as conn:
        _init(conn)
        conn.execute("""
            UPDATE itkoders_knowledge_suggestions
            SET status=%s, reviewed_at=NOW(), reviewed_document_id=%s
            WHERE id=%s AND status='pending'
        """, ("approved" if decision == "approve" else "rejected",
              document["id"] if document else None, int(suggestion_id)))
    return {"id": int(suggestion_id), "status": "approved" if decision == "approve" else "rejected",
            "document": document}
