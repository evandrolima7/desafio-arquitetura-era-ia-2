# INC-04 · Custo de entrada do modelo

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc04-prefixo-reutilizado`.

`/admin/calls` retornou `cached_tokens=[0, 0]` e custos de US$ 0,0044925 e US$ 0,0045175 nas duas chamadas `answer` da execução integral.

Em `app/assistant/prompt.py` na baseline, `system_prompt()` retornava `f"Data e hora atual: {now}\n\n{MANUAL}"`. A hora mudava no começo da primeira mensagem, interrompendo o prefixo comum antes do mínimo de 1.024 tokens. O changelog registra a introdução do relógio em 12/08.

[ADR 0003](../adr/0003-prefixo.md). Itens `inc04-prefixo-reutilizado` e `inc06-trace-development`.
