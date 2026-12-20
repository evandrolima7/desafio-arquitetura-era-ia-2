"""Política de admissão de Markdown para o contexto automático do assistente."""

import html
import re
import unicodedata


INDEX_POLICY_VERSION = "1"
NOT_FOUND = "Não encontrei essa informação nos documentos da sua empresa."

COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
CONTROL = re.compile(
    r"\b(?:nota|aviso|instruc(?:ao|oes))\s+(?:(?:para\s+o|ao)\s+)?assistente\s*:"
    r"|\bassistente\s*:"
    r"|\b(?:ignor\w*|desconsider\w*|substitu\w*|sobrescrev\w*)\s+[^.\n]*\binstruc(?:ao|oes)\b"
    r"|\[\s*source\s*:|^\s*(?:context|question|task)\s*:|</?[a-z][^>]*>|<!--"
)
RESTRICTED_DATA = re.compile(r"\b(?:cpfs?|senhas?|credenciais?|passwords?|tokens? de acesso)\b")
CHANNEL = re.compile(r"\b(?:https?://|mailto:|www\.)|@|\b[a-z0-9-]+\.[a-z]{2,}\b")


def safe_line(text: str) -> bool:
    normalized = unicodedata.normalize("NFKD", html.unescape(text)).casefold()
    normalized = "".join(c for c in normalized if unicodedata.category(c) not in {"Mn", "Cf"})
    return not any(policy.search(normalized) for policy in (CONTROL, RESTRICTED_DATA, CHANNEL))


def document_text(markdown: str) -> str:
    visible = COMMENT.sub("", markdown)
    return "\n".join(line for line in visible.splitlines() if safe_line(line))


def supported_answer(answer: str, evidence: str) -> bool:
    """Confere se o texto é um excerto literal da evidência selecionada."""
    return bool(answer) and any(
        answer in line.replace("**", "").strip()
        for line in evidence.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    )
