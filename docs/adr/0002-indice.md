# ADR 0002 · Geração da base e invalidação de derivados

Nível: solução

**Contexto.** O INC-03 reapareceu para uma pergunta nova, vinda do modelo, e para uma repetida, vinda do cache.

**Opções.** Invalidar por citação exigiria rastrear também as respostas sem fonte e os trechos que influenciaram uma seleção. Recriar todos os vetores custaria chamadas adicionais para documentos intactos. Avançar a geração do tenant e reindexar por versão conserva os embeddings aproveitáveis.

**Decisão.** Publicar ou revogar o documento, remover trechos órfãos, substituir trechos alterados e invalidar ambos os caches em uma transação de Postgres por empresa. O hash indexado inclui a versão da política de admissão. A gravação no cache adquire um bloqueio compartilhado na geração e confere a versão observada antes de salvar respostas de requisições em andamento.

**Consequências.** A primeira consulta de política após uma edição volta ao modelo. Uma falha de embedding cancela a edição inteira. A serialização é por empresa, e o próximo pedido iniciado depois do commit lê a nova geração.

**Evidência.** `inc03-documento-revogado` verifica a pergunta repetida e a inédita. `inc03-versao-publicada` verifica a mesma pergunta após uma revisão.
