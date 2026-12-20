"""Base de conhecimento de cada empresa: documentos publicados pelo RH, chunking e indexação."""

import hashlib
import logging
from pathlib import Path

from . import cache, config, content as policy, db, llm

log = logging.getLogger("assistant.knowledge")


def content_hash(title: str, content: str) -> str:
    return hashlib.sha256(f"{title}\n{content}".encode()).hexdigest()


def parse_markdown(text: str, fallback_title: str) -> tuple[str, str]:
    """Separa o front matter (só o campo title é lido) do corpo do documento."""
    title = fallback_title
    body = text
    if text.startswith("---\n"):
        header, _, body = text[4:].partition("\n---\n")
        for line in header.splitlines():
            key, _, value = line.partition(":")
            if key.strip() == "title" and value.strip():
                title = value.strip()
    return title, body.strip()


def chunk(title: str, content: str) -> list[str]:
    sections: list[tuple[str, list[str]]] = [("", [])]
    for line in content.splitlines():
        if line.startswith("## "):
            sections.append((line[3:].strip(), []))
        elif not line.startswith("# "):
            sections[-1][1].append(line)

    chunks = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        header = f"# {title} | {section}" if section else f"# {title}"
        current = ""
        for paragraph in body.split("\n\n"):
            if current and len(current) + len(paragraph) > config.CHUNK_MAX_CHARS:
                chunks.append(f"{header}\n{current.strip()}")
                current = ""
            current += paragraph + "\n\n"
        if current.strip():
            chunks.append(f"{header}\n{current.strip()}")
    return chunks


def lock_tenant(conn, tenant_id: str) -> bool:
    created = conn.execute("INSERT INTO knowledge_state (tenant_id) VALUES (%s) ON CONFLICT DO NOTHING",
                           (tenant_id,)).rowcount
    conn.execute("SELECT generation FROM knowledge_state WHERE tenant_id = %s FOR UPDATE", (tenant_id,))
    return bool(created)


def generation(tenant_id: str) -> int:
    with db.connect() as conn:
        state = conn.execute("SELECT generation FROM knowledge_state WHERE tenant_id = %s", (tenant_id,)).fetchone()
    return state[0] if state else 0


def upsert_document(conn, tenant_id: str, doc_id: str, title: str, content: str) -> None:
    conn.execute(
        "INSERT INTO documents (tenant_id, doc_id, title, content, content_hash) VALUES (%s, %s, %s, %s, %s) "
        "ON CONFLICT (tenant_id, doc_id) DO UPDATE SET title = EXCLUDED.title, content = EXCLUDED.content, "
        "content_hash = EXCLUDED.content_hash, updated_at = NOW()",
        (tenant_id, doc_id, title, content, content_hash(title, content)),
    )


def publish(tenant_id: str, doc_id: str, title: str, content: str) -> dict:
    with db.connect() as conn, conn.transaction():
        lock_tenant(conn, tenant_id)
        upsert_document(conn, tenant_id, doc_id, title, content)
        return reindex(conn, tenant_id)


def revoke(tenant_id: str, doc_id: str) -> dict | None:
    with db.connect() as conn, conn.transaction():
        lock_tenant(conn, tenant_id)
        deleted = conn.execute("DELETE FROM documents WHERE tenant_id = %s AND doc_id = %s",
                               (tenant_id, doc_id)).rowcount
        if deleted:
            return reindex(conn, tenant_id, revoked=True)
    return None


def list_documents(tenant_id: str) -> list[dict]:
    with db.connect() as conn:
        rows = conn.execute("SELECT doc_id, title, updated_at FROM documents WHERE tenant_id = %s ORDER BY doc_id",
                            (tenant_id,)).fetchall()
    return [{"doc_id": r[0], "title": r[1], "updated_at": r[2].isoformat()} for r in rows]


def reindex(conn, tenant_id: str, *, revoked: bool = False) -> dict:
    """Atualiza derivados na transação de publicação ou revogação da empresa."""
    removed = conn.execute(
        "DELETE FROM chunks AS c WHERE c.tenant_id = %s AND NOT EXISTS "
        "(SELECT 1 FROM documents AS d WHERE d.tenant_id = c.tenant_id AND d.doc_id = c.doc_id)",
        (tenant_id,),
    ).rowcount
    documents = conn.execute(
        "SELECT doc_id, title, content, content_hash, indexed_hash FROM documents "
        "WHERE tenant_id = %s ORDER BY doc_id", (tenant_id,),
    ).fetchall()
    summary = {"indexed": [], "unchanged": []}
    for doc_id, title, content, raw_hash, indexed_hash in documents:
        doc_hash = f"{policy.INDEX_POLICY_VERSION}:{raw_hash}"
        if indexed_hash == doc_hash:
            summary["unchanged"].append(doc_id)
            continue
        pieces = chunk(title, policy.document_text(content)) if policy.safe_line(title) else []
        vectors = llm.embed(pieces) if pieces else []
        conn.execute("DELETE FROM chunks WHERE tenant_id = %s AND doc_id = %s", (tenant_id, doc_id))
        for ordinal, (text, vector) in enumerate(zip(pieces, vectors, strict=True)):
            conn.execute(
                "INSERT INTO chunks (tenant_id, doc_id, doc_hash, ordinal, title, content, embedding) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s::vector)",
                (tenant_id, doc_id, doc_hash, ordinal, title, text, db.vector_literal(vector)),
            )
        conn.execute("UPDATE documents SET indexed_hash = %s WHERE tenant_id = %s AND doc_id = %s",
                     (doc_hash, tenant_id, doc_id))
        summary["indexed"].append(doc_id)
    if summary["indexed"] or removed or revoked:
        cache.invalidate(conn, tenant_id)
    log.info("reindex tenant=%s indexed=%s unchanged=%s", tenant_id, summary["indexed"], summary["unchanged"])
    return summary


def seed() -> None:
    """Carrega a base inicial uma vez por empresa e verifica a versão dos derivados."""
    base = Path(config.KNOWLEDGE_BASE_DIR)
    for tenant_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        tenant_id = tenant_dir.name
        with db.connect() as conn, conn.transaction():
            first_start = lock_tenant(conn, tenant_id)
            has_documents = conn.execute("SELECT 1 FROM documents WHERE tenant_id = %s LIMIT 1",
                                         (tenant_id,)).fetchone()
            if first_start and not has_documents:
                for path in sorted(tenant_dir.glob("*.md")):
                    title, body = parse_markdown(path.read_text(encoding="utf-8"), path.stem)
                    upsert_document(conn, tenant_id, path.stem, title, body)
            reindex(conn, tenant_id)
