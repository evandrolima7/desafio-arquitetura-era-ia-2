# INC-01 · Cache de políticas entre empresas

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc01-cache-isolado`.

O teste de isolamento de políticas registrou `semantic_cache` e `exact_cache` para respostas incompatíveis com a empresa autenticada. O controle com dois colegas da Estrela retornou `exact_cache` e zero chamadas adicionais à tarefa `answer`.

Em `app/assistant/cache.py` na baseline, `exact_key(question)` fazia o hash apenas da pergunta normalizada. `get_semantic` ordenava toda a tabela pela distância vetorial sem `WHERE tenant_id`. Essas consultas em `main.py` aconteciam antes do filtro por empresa em `retrieval.search`.

[ADR 0001](../adr/0001-cache.md). Itens `inc01-cache-isolado` e `cache-politica-mesma-empresa`.
