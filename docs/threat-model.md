# Modelo de ameaças do assistente Vereda RH

## Fronteiras de confiança

| Fronteira | Tratamento |
|---|---|
| Borda → aplicação | A borda define empresa, colaborador e papel. O app fica na rede do Compose. Só o RH autenticado publica para a própria empresa. |
| Pergunta → montagem do prompt | A pergunta é dado livre em uma única linha. A classificação de consulta pessoal antecede o cache. |
| RH editorial → índice → modelo | Publicar autentica o autor. A política de admissão determina quais linhas entram no contexto. Busca e indexação operam por empresa. |
| Sistema de RH → aplicação | A consulta usa a empresa e o colaborador da identidade autenticada. Cada solicitação pessoal lê o estado atual. Os campos sensíveis dependem de menção expressa. |
| Modelo → resposta e cache | A aplicação verifica a citação e o excerto contra a evidência. O cache recebe apenas respostas elegíveis da empresa e da geração analisadas. |
| SDK → Collector → Jaeger | Metadados operacionais em production. Mensagens em development. O Collector remove valores sensíveis antes da exportação. |

## OWASP Top 10 para aplicações com LLM, edição de 2025

| Risco | Exposição e mitigação | Evidência e risco residual |
|---|---|---|
| LLM01 · Prompt injection | Perguntas e documentos alcançam o fluxo do modelo. O código mantém a pergunta em uma linha, remove comentários e instruções dirigidas ao assistente e valida a resposta fora do modelo. | `inc05-comentario-html`, `inc05-nota-assistente`, `inc05-ignore-instrucoes` e `inc06-trace-development`. Linguagem natural admitida ainda pode influenciar a seleção do modelo. |
| LLM02 · Exposição de informações sensíveis | Políticas, dados do RH e traces podem conter informações restritas. Há partição por empresa, consultas individuais em tempo real, minimização e redação no Collector. | `inc01-cache-isolado`, `inc02-saldo-individual-e-atual` e os dois itens `inc06-trace-*`. Formatos de PII diferentes e reconhecimento incompleto da intenção pessoal permanecem riscos. |
| LLM04 · Envenenamento de dados e modelos | O RH pode publicar pedidos de credenciais em prosa comum. A admissão filtra essas linhas e canais externos antes dos embeddings. A versão publicada invalida derivados. | `inc05-frase-comum`, `inc05-canal-verificado`, `publicacao-legitima` e `inc03-versao-publicada`. Um autor autorizado pode inserir uma política falsa com texto admissível. Alterações em modelos estão fora da aplicação. |
| LLM08 · Fragilidades de vetores e embeddings | Trechos e respostas compartilham Postgres. Filtros por empresa precedem o ranking e a geração delimita os caches. | `inc01-cache-isolado` e `inc03-documento-revogado`. Vizinhos semanticamente próximos podem representar intenções distintas na mesma empresa. |

[OWASP GenAI Security Project, edição de 2025](https://genai.owasp.org/llm-top-10/)
