# INC-06 · Dados pessoais em traces

Em um Compose limpo na tag `v1-baseline`, rode `python evals/run.py suite --only inc06-trace-production`.

A API do Jaeger apresentou apenas o span `ask`, com captura de conteúdo e presença de formatos sensíveis. O relatório registra indicadores booleanos.

Em `app/assistant/prompt.py` na baseline, `employee_block` inseria CPF e salário no contexto de qualquer pergunta pessoal. Em `main.py`, a consulta gravava `app.prompt`, `app.question` e `app.answer` sem consultar o ambiente. `telemetry.py` exportava esses atributos direto ao Jaeger.

[ADR 0005](../adr/0005-telemetria.md). Itens `inc06-trace-production` e `inc06-trace-development`.
