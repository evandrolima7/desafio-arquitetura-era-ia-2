# ADR 0005 · Captura por ambiente e redação no Collector

Nível: solução

**Contexto.** No INC-06, o trace continha dados pessoais do RH e tinha granularidade insuficiente para localizar a origem de uma falha.

**Opções.** Desabilitar o conteúdo em todos os ambientes impediria o diagnóstico do contexto pelo suporte. Redigir exclusivamente no SDK dependeria de cada ponto de instrumentação. Separar a decisão de captura da redação de exportação atende aos dois públicos.

**Decisão.** `APP_ENV=development` é a configuração que habilita o envio das mensagens ao Collector. Em qualquer outro valor, o SDK emite metadados e contagens. O Collector remove campos sensíveis e redige padrões de CPF e valores monetários antes de encaminhar ao Jaeger. Consultas de saldo e benefícios recebem para o modelo apenas o conjunto de campos necessário a esses casos. CPF e salário só entram em resposta a uma menção explícita no pedido pessoal.

**Consequências.** Até valores legítimos de políticas podem aparecer redigidos em desenvolvimento. A configuração trata os formatos usados no projeto e atributos dedicados. PII em outros formatos exige ampliar essa política antes de trazer fontes novas.

**Evidência.** `inc06-trace-production` verifica spans, atributos e ausência de conteúdo sensível. `inc06-trace-development` confere mensagens, horário e duas sentinelas de redação.
