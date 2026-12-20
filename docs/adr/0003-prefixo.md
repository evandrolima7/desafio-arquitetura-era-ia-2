# ADR 0003 · Prefixo estável e relógio por chamada

Nível: software

**Contexto.** No INC-04 as chamadas tinham custo integral de entrada após o relógio ser colocado no começo do prompt.

**Opções.** Remover o relógio perderia contexto para prazos. Agrupar timestamps em janelas reduziria a precisão e ainda quebraria o prefixo de forma periódica. Mover o campo variável para depois do manual preserva o relógio por requisição.

**Decisão.** Começar a mensagem de sistema pelo manual fixo. Anexar a hora de Brasília calculada na construção de cada mensagem. Manter empresa, pergunta e trechos na mensagem do usuário.

**Consequências.** Uma revisão do manual inicia um prefixo novo. O desconto continua dependente do tamanho do prefixo e da janela do provider.

**Evidência.** `inc04-prefixo-reutilizado` registra tokens reaproveitados e custo em duas chamadas. `inc06-trace-development` verifica o timestamp enviado ao modelo.
