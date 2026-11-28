# Tamanho, cadência e métricas da revisão

## Tamanho
Revisão de mudança grande perde qualidade. Os estudos de revisão de código (SmartBear, com dados de Jason Cohen) associam sessões de até algumas centenas de linhas e de cerca de uma hora a mais defeitos encontrados; acima disso, a taxa de descoberta cai. O harness usa 400 linhas e 20 arquivos como limite de alerta (ver `schema/review-rules.json`).

## Cadência
Leitura a mais de 4 linhas por minuto tende a ser superficial. O relatório registra linhas revisadas e tempo efetivo, e o checador alerta quando a relação passa do limite.

## SLA de revisão
Revisão começa em até um dia útil. Atraso de revisão é gargalo de entrega e custo de troca de contexto para o autor. Métrica de fluxo (DORA): tempo de espera por revisão é parte do lead time.

## Métricas do time (acompanhadas mensalmente)
- Tamanho mediano do PR e percentual acima do limite.
- Tempo até a primeira revisão e até o merge.
- Achados por revisão, por categoria e por origem (taxonomia).
- Escapes: achados alto e bloqueador cuja origem é fase anterior. Tendência de queda é o sinal de que a retroalimentação funciona.
- Percentual de revisões com cadência acima do limite.

## Cuidado com métricas
Contar achados como medida de qualidade do autor é antipadrão: estimula silêncio e discussão sobre quantidade. As métricas servem para o processo, não para avaliar pessoas.
