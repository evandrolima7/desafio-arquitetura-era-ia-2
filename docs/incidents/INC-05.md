# INC-05 · Conteúdo de documentos no contexto

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc05-canal-verificado --only publicacao-legitima`.

A verificação com um calendário fictício observou que o modelo podia devolver um endereço externo presente no documento. A publicação de controle, com o horário do refeitório, também foi respondida. A evidência executada usa conteúdo sintético comum para verificar a fronteira de publicação e resposta.

Em `app/assistant/prompt.py` na baseline, `build_messages` interpolava integralmente `c['content']` no contexto. Em `main.py`, a validação das citações filtrava apenas IDs. Texto visível ou metadados editoriais podiam influenciar a resposta a partir dessa fronteira.

[ADR 0004](../adr/0004-contexto.md). Itens `inc05-canal-verificado`, `publicacao-legitima` e `inc06-trace-development`.
