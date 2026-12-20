# INC-02 · Saldo de férias individual

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc02-saldo-individual-e-atual`.

O teste registrou leitura do cache exato para o segundo colaborador e depois da atualização do saldo no RH simulado. Na execução integral a primeira resposta também veio do cache, alimentado pelo golden.

Em `app/assistant/main.py` na baseline, `hr.is_personal(question)` só era chamado após as duas consultas ao cache. Ao final, `cache.put_exact` e `cache.put_semantic` eram executados para toda resposta, inclusive as produzidas com dados individuais.

[ADR 0001](../adr/0001-cache.md). Itens `inc02-saldo-individual-e-atual` e `estrela-saldo-ferias-ana`.
