# ADR 0001 · Escopo e elegibilidade do cache

Nível: solução

**Contexto.** No INC-01 o escopo de busca já incluía a empresa, mas ambos os caches respondiam antes da busca. No INC-02 um saldo individual e mutável foi tratado como política compartilhada.

**Opções.** Desligar os caches eliminaria o reaproveitamento das políticas. Incluir o colaborador na chave isolaria pessoas, mas conservaria saldos desatualizados e impediria o compartilhamento de políticas entre colegas. Separar respostas de política das consultas pessoais mantém o reaproveitamento com fronteiras explícitas.

**Decisão.** Classificar a pergunta antes do primeiro acesso ao cache. Uma consulta pessoal lê o RH atual e usa o modelo em toda chamada. A chave exata combina empresa e pergunta normalizada. Ambas as consultas exigem empresa e geração da base. A consulta semântica só compara os vetores dessa partição lógica e mantém o limiar de 0,92.

**Consequências.** Consultas pessoais têm custo de modelo em cada acesso. A classificação existente por palavras-chave limita a cobertura de perguntas pessoais em linguagem livre.

**Evidência.** `inc01-cache-isolado`, `cache-politica-mesma-empresa` e `inc02-saldo-individual-e-atual`. O item de compartilhamento confere o contador da tarefa `answer` no provider.
