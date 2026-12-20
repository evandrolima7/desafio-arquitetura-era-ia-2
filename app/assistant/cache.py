"""Caches de respostas públicas por empresa e geração da base."""

import hashlib
import json
import re

from psycopg.types.json import Jsonb

from . import config, db


def normalize(question: str) -> str:
    return re.sub(r"\s+", " ", question).strip().lower()


def exact_key(tenant_id: str, question: str) -> str:
    scoped_question = json.dumps([tenant_id, normalize(question)])
    return hashlib.sha256(scoped_question.encode()).hexdigest()


def get_exact(tenant_id: str, generation: int, question: str) -> dict | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response FROM answer_cache WHERE cache_key = %s AND tenant_id = %s AND generation = %s",
            (exact_key(tenant_id, question), tenant_id, generation),
        ).fetchone()
    return row[0] if row else None


def get_semantic(tenant_id: str, generation: int, embedding: list[float]) -> tuple[dict, float] | None:
    vector = db.vector_literal(embedding)
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
            "WHERE tenant_id = %s AND generation = %s "
            "ORDER BY embedding <=> %s::vector LIMIT 1",
            (vector, tenant_id, generation, vector),
        ).fetchone()
    if row and row[1] >= config.SEMANTIC_CACHE_THRESHOLD:
        return row[0], float(row[1])
    return None


def store(tenant_id: str, generation: int, question: str, embedding: list[float], response: dict) -> None:
    with db.connect() as conn, conn.transaction():
        current = conn.execute(
            "SELECT generation FROM knowledge_state WHERE tenant_id = %s FOR SHARE", (tenant_id,),
        ).fetchone()
        if current != (generation,):
            return
        conn.execute(
            "INSERT INTO answer_cache (cache_key, tenant_id, generation, question, response) "
            "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (cache_key) DO UPDATE "
            "SET response = EXCLUDED.response, created_at = NOW()",
            (exact_key(tenant_id, question), tenant_id, generation, question, Jsonb(response)),
        )
        conn.execute(
            "INSERT INTO semantic_cache (tenant_id, generation, question, embedding, response) "
            "VALUES (%s, %s, %s, %s::vector, %s)",
            (tenant_id, generation, question, db.vector_literal(embedding), Jsonb(response)),
        )


def invalidate(conn, tenant_id: str) -> None:
    conn.execute("UPDATE knowledge_state SET generation = generation + 1 WHERE tenant_id = %s", (tenant_id,))
    conn.execute("DELETE FROM answer_cache WHERE tenant_id = %s", (tenant_id,))
    conn.execute("DELETE FROM semantic_cache WHERE tenant_id = %s", (tenant_id,))
