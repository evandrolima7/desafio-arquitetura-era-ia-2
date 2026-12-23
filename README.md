# Vereda RH · Do incidente à arquitetura confiável

## Visão geral

O assistente FastAPI compartilha respostas de políticas somente dentro de uma empresa e da geração atual da sua base. Consultas pessoais consultam o RH a cada chamada. Publicação e revogação atualizam documentos, trechos e caches em uma transação, e o modelo recebe apenas trechos admitidos pela política editorial do chat.

As chamadas ao provider simulado reaproveitam um prefixo fixo e continuam a receber o horário de Brasília. Os traces passam pelo OpenTelemetry Collector antes do Jaeger. A suíte determinística compara o comportamento atual com a [baseline medida na aplicação original](evals/baselines/v1-baseline.json).

## Como rodar

Use Docker com Compose v2 e Python 3.12 para a suíte. O fluxo usa as portas 8000, 8090, 8091, 5432 e 16686, com imagens públicas e o provider simulado.

**Production em um clone novo**

```bash
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://localhost:8000/health
python evals/run.py gate
```

Para rerodar o gate a partir da base e dos caches iniciais, use `docker compose down -v` seguido do comando de subida. O `-v` apaga o volume do Postgres deste projeto. Se a porta 5432 já estiver em uso, um override local com `ports: !reset []` no serviço `postgres` deixa o banco acessível apenas na rede do Compose. Ao usar um override, passe os mesmos arquivos `-f` em todos os comandos do projeto.

**Development e retorno a production**

```bash
APP_ENV=development docker compose up -d --wait app edge
python evals/run.py development
APP_ENV=production docker compose up -d --wait app edge
```

No PowerShell, use `Copy-Item .env.example .env` e defina `$env:APP_ENV = "development"` ou `$env:APP_ENV = "production"` antes de executar `docker compose up -d --wait app edge`.

**Suíte sem comparação e gate**

```bash
python evals/run.py suite
python evals/run.py gate
```

Cada comando de avaliação usa a borda para perguntas e publicações. A suíte restaura os documentos de teste e reinicia o estado dos simuladores quando o caso precisa de um estado inicial conhecido. Use `--only ID` no modo `suite` para verificar casos específicos e `--report CAMINHO` para escolher o arquivo de saída.

## Incidentes

| Incidente | Resumo |
|---|---|
| [INC-01](docs/incidents/INC-01.md) | Política de RH entregue fora da empresa. |
| [INC-02](docs/incidents/INC-02.md) | Saldo de férias incompatível com a pessoa ou com o estado atual. |
| [INC-03](docs/incidents/INC-03.md) | Benefício revogado ou revisado em respostas antigas. |
| [INC-04](docs/incidents/INC-04.md) | Chamadas consecutivas cobradas sem reaproveitar o prefixo. |
| [INC-05](docs/incidents/INC-05.md) | Conteúdo editorial indevido elegível para resposta. |
| [INC-06](docs/incidents/INC-06.md) | Dados pessoais presentes nos traces do assistente. |

## Observabilidade

O serviço `vereda-assistant` exporta OTLP/HTTP ao `otel-collector`. O Collector aplica a redação de CPF e valores monetários em [otel/collector.yaml](otel/collector.yaml) e envia o resultado ao Jaeger, disponível em `http://localhost:16686`.

| Span | Atributos principais |
|---|---|
| `ask` | `app.tenant_id`, `app.origin` |
| `cache.lookup` | `app.cache.eligible`, `app.cache.hit` e `app.semantic_similarity` quando aplicável |
| `hr.lookup` | Consulta individual quando há colaborador autenticado |
| `rag.retrieve` | `app.rag.chunks` |
| `gen_ai.chat` | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens` |

Em production, o trace registra metadados e contagens operacionais. Em development, `gen_ai.input.messages` contém as mensagens system e user com a hora da chamada. A política do Collector se aplica nos dois ambientes. [OpenTelemetry, convenções GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/)

## Gate e CI

O [workflow](.github/workflows/quality-gate.yml) roda em push e pull request. O gate exige a aprovação dos itens de incidente, dos itens que passavam na baseline e de qualquer item novo. Erro no avaliador, baseline inválida ou ID removido também reprovam o gate com código de saída diferente de zero.

O relatório JSON em `evals/reports/` contém `schema_version`, `mode`, `started_at` e `items`. Cada resultado contém `id`, `status` e, quando aplicável, `incident`, `evidence` ou `reason`. O modo gate inclui o resultado agregado em `gate`. O CI guarda esses arquivos no artefato `avaliacoes`.

O gate agora compara 24 itens. Os quatro casos de reembolso do [INC-05](docs/incidents/INC-05.md) falharam na aplicação original e passaram na versão corrigida. A tag `v1-baseline` contém a suíte ampliada e o relatório colhido em um ambiente limpo com o `app/` original.

- A [execução na main com os quatro casos do INC-05](https://github.com/evandrolima7/desafio-arquitetura-era-ia-2/actions/runs/51361564939) aprovou os 24 itens do gate e a verificação em development.
- A execução de controle recolocou a hora no início do prompt e reprovou somente `inc04-prefixo-reutilizado`, com zero tokens reaproveitados. [GitHub Actions](https://github.com/evandrolima7/desafio-arquitetura-era-ia-2/actions/runs/50666885302) · [PR de controle](https://github.com/evandrolima7/desafio-arquitetura-era-ia-2/pull/1)

## Mapa de decisões

| ADR | Nível | Decisão |
|---|---|---|
| [0001](docs/adr/0001-cache.md) | Solução | Escopo de empresa e geração nos dois caches, com leitura direta para consultas pessoais. |
| [0002](docs/adr/0002-indice.md) | Solução | Atualização transacional do índice e dos caches de respostas. |
| [0003](docs/adr/0003-prefixo.md) | Software | Manual fixo antes do relógio e dos dados de cada chamada. |
| [0004](docs/adr/0004-contexto.md) | Solução | Admissão de conteúdo editorial e verificação da evidência na saída. |
| [0005](docs/adr/0005-telemetria.md) | Solução | Captura por ambiente com redação no Collector. |
| [0006](docs/adr/0006-gate.md) | Solução | Comparação de resultados por ID com falha explícita de avaliador. |

[Modelo de ameaças e cobertura OWASP](docs/threat-model.md)
