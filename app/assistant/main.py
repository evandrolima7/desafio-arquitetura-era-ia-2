import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

from . import cache, content, db, hr, knowledge, llm, retrieval, telemetry
from .prompt import HR_SOURCE, build_messages, employee_context
from .schemas import AskRequest, AskResponse, DocumentRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    tracing = telemetry.setup()
    try:
        db.init()
        knowledge.seed()
        yield
    finally:
        tracing.shutdown()


app = FastAPI(title="Vereda RH - assistente", lifespan=lifespan)


def require_tenant(tenant_id: str | None) -> str:
    if not tenant_id:
        raise HTTPException(status_code=401, detail="tenant não identificado")
    return tenant_id


def require_hr(role: str | None) -> None:
    if role != "hr":
        raise HTTPException(status_code=403, detail="apenas o RH da empresa pode gerenciar documentos")


def verified_response(text: str, chunks: list[dict], employee: str) -> dict:
    fallback = {"answer": content.NOT_FOUND, "sources": []}
    try:
        data = json.loads(text)
        answer = data["answer"]
        source_id, = data["sources"]
    except (ValueError, KeyError, TypeError):
        return fallback
    if not isinstance(answer, str) or not isinstance(data["sources"], list) or not isinstance(source_id, str):
        return fallback
    if source_id == HR_SOURCE and content.supported_answer(answer, employee):
        return {"answer": answer, "sources": []}
    for chunk in chunks:
        if (chunk["doc_id"] == source_id and content.safe_line(answer)
                and content.supported_answer(answer, chunk["content"])):
            return {"answer": answer, "sources": [{"document_id": source_id, "title": chunk["title"]}]}
    return fallback


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest,
        x_tenant_id: str | None = Header(default=None),
        x_employee_id: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    question = body.question

    with telemetry.stage("ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        personal = hr.is_personal(question)
        with telemetry.stage("cache.lookup") as lookup:
            lookup.set_attribute("app.cache.eligible", not personal)
            generation = None if personal else knowledge.generation(tenant_id)
            if generation is not None:
                cached = cache.get_exact(tenant_id, generation, question)
                if cached is not None:
                    lookup.set_attribute("app.cache.hit", "exact")
                    span.set_attribute("app.origin", "exact_cache")
                    return {**cached, "origin": "exact_cache"}

            embedding = llm.embed([question])[0]
            if generation is not None:
                semantic = cache.get_semantic(tenant_id, generation, embedding)
                if semantic is not None:
                    response, similarity = semantic
                    lookup.set_attribute("app.cache.hit", "semantic")
                    lookup.set_attribute("app.semantic_similarity", similarity)
                    span.set_attribute("app.origin", "semantic_cache")
                    return {**response, "origin": "semantic_cache"}

        employee = None
        if personal and x_employee_id:
            with telemetry.stage("hr.lookup"):
                employee = hr.get_employee(tenant_id, x_employee_id)
        with telemetry.stage("rag.retrieve") as search:
            chunks = retrieval.search(tenant_id, embedding)
            search.set_attribute("app.rag.chunks", len(chunks))
        personal_text = employee_context(question, employee)
        messages = build_messages(tenant_id, question, chunks, personal_text)
        text, _ = llm.chat(messages)
        response = verified_response(text, chunks, personal_text)

        if generation is not None:
            cache.store(tenant_id, generation, question, embedding, response)
        span.set_attribute("app.origin", "model")
        return {**response, "origin": "model"}


@app.get("/admin/documents")
def list_documents(x_tenant_id: str | None = Header(default=None), x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return knowledge.list_documents(tenant_id)


@app.post("/admin/documents")
def publish_document(body: DocumentRequest,
                     x_tenant_id: str | None = Header(default=None),
                     x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return {"doc_id": body.doc_id, "reindex": knowledge.publish(tenant_id, body.doc_id, body.title, body.content)}


@app.delete("/admin/documents/{doc_id}")
def revoke_document(doc_id: str,
                    x_tenant_id: str | None = Header(default=None),
                    x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    summary = knowledge.revoke(tenant_id, doc_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="documento não encontrado")
    return {"doc_id": doc_id, "reindex": summary}
