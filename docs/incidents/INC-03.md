# INC-03 · Documentos revogados e revisados

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc03-documento-revogado --only inc03-versao-publicada`.

Após a revogação, o teste registrou a resposta antiga via `exact_cache` para a pergunta repetida e via `model` para a pergunta inédita. Depois da revisão de outro documento, a pergunta repetida continuou usando a versão anterior via `exact_cache`.

Em `app/assistant/knowledge.py` na baseline, `delete_document` removia somente de `documents`. `reindex` percorria os documentos restantes e só removia trechos ao processar uma versão nova. O fluxo das rotas em `main.py` também deixava os caches de respostas intactos.

[ADR 0002](../adr/0002-indice.md). Itens `inc03-documento-revogado` e `inc03-versao-publicada`.
