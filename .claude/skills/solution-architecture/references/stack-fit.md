# Adequação da stack às metas de RNF

Guia de raciocínio por família de componente. Cada pergunta aponta o que medir ou verificar. Nenhuma resposta vale sem o contexto real do projeto e sem medição.

## Linguagem e runtime
- Qual o perfil da carga: CPU, I/O, memória, ou concorrência de conexões?
- O runtime usado está numa versão suportada, e a versão tem ganhos relevantes para o gargalo?
- Há alocação excessiva, serialização repetida ou bloqueio síncrono em código assíncrono?
- Antes de trocar a linguagem: o gargalo é a linguagem ou o algoritmo, a consulta, a rede ou a configuração?

## Banco de dados
- Qual o padrão de acesso (leitura intensiva, escrita concorrente, relatórios, lotes)?
- O isolamento de transação e o locking explicam a contenção medida?
- Índices, planos de execução e tamanho das consultas foram revisados?
- Há ORM gerando consultas ineficientes (N+1, carregamento desnecessário)?
- Restrições de licença, operação e competência do time pesam na decisão?
- Replicação, particionamento ou leitura em réplica resolvem a meta sem trocar o motor?
- Trocar o motor é justificado apenas se a meta não for atingível dentro dele, com prova.

## Protocolo e integração
- Qual o custo de serialização, tamanho de payload e número de idas e voltas por operação?
- A integração externa é imposta por contrato? Nesse caso a restrição fica na RC, e o trecho interno pode ser otimizado ou desacoplado com adaptador.
- Há chamadas síncronas em cadeia que poderiam ser assíncronas, em lote ou em cache?
- Timeouts, retentativas e circuit breakers estão configurados e alinhados com o RNF de disponibilidade?

## Mensageria e processamento assíncrono
- A meta de latência exige resposta síncrona, ou o requisito aceita processamento posterior?
- Garantia de entrega e ordenação são necessárias, e qual o custo delas?
- A fila suporta o pico medido, com reprocessamento e consumidor idempotente?

## Cache
- Qual a taxa de acerto esperada e o custo de invalidação?
- O dado pode ficar desatualizado pelo tempo declarado na spec?
- Cache de dado pessoal exige controle de retenção e acesso (lgpd-privacy-review).

## Infraestrutura e operação
- Dimensionamento, limites de recurso e autoescala batem com a carga medida?
- Há gargalo de rede entre componentes (mesma zona, proximidade do banco)?
- Observabilidade permite localizar o gargalo sem ter que adivinhar?

## Como registrar o veredito
Para cada RNF: componente responsável, medição atual (se houver), veredito, plano de medição e, se for `trocar`, o ADR e a prova que sustentam a decisão.
