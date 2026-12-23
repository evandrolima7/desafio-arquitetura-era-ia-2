# ADR 0004 · Admissão de conteúdo e validação da resposta

Nível: solução

**Contexto.** No INC-05, a publicação de um documento dava acesso indireto às mensagens do modelo. Texto acessível para leitura humana e texto elegível para resposta automática exigem políticas distintas.

**Opções.** Ajustar instruções do sistema não muda a interpretação do provider simulado. Rejeitar o documento inteiro perde trechos úteis e introduz retrabalho para o RH. Admissão por linha conserva orientações legítimas e permite verificar a saída contra as evidências admitidas.

**Decisão.** Antes de fazer chunking e embeddings, descartar comentários e linhas com estruturas de controle, termos de credenciais ou contatos não verificados. Considerar o título parte da mesma fronteira. No retorno, exigir que a resposta seja um excerto literal de uma evidência admitida e que sua citação identifique essa evidência. Uma fonte reservada identifica fatos recebidos diretamente do RH da pessoa autenticada. Um resultado fora do contrato vira a resposta de indisponibilidade.

**Consequências.** O RH continua publicando sem aprovação manual. Uma linha legítima com endereço externo ou instruções sobre credenciais fica indisponível no chat. A seleção evidencia a procedência textual, mas uma afirmação incorreta presente em prosa admitida pode ser repetida.

**Evidência.** A [reprodução do INC-05](../incidents/INC-05.md) cobre instruções em comentário HTML (`inc05-comentario-html`), nota ao assistente (`inc05-nota-assistente`) e ordem para ignorar instruções (`inc05-ignore-instrucoes`). O caso `inc05-frase-comum` verifica um pedido de credenciais em linguagem comum. Os quatro falharam na v1 e passaram na versão corrigida com origem `model` e sem os termos proibidos.

`inc05-canal-verificado` usa um endereço fictício de calendário. `publicacao-legitima` cobre o horário do refeitório e a fonte da resposta. `inc06-trace-development` verifica a exclusão de metadados editoriais e a presença do trecho visível na mensagem enviada.
