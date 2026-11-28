# Padrões para aplicações de dados intensivos

Base: a literatura de sistemas de dados intensivos (Kleppmann, *Designing Data-Intensive Applications*) e os padrões de transação e mensageria de microservices.io. O objetivo é decidir com perguntas explícitas, não com nomes de produto.

## 1. Três preocupações e como medi-las
- **Confiabilidade:** o sistema continua correto sob falha (replicação, backup testado, idempotência).
- **Escalabilidade:** o sistema acompanha o crescimento de carga ou de dados (partição, réplica, cache).
- **Manutenibilidade:** o sistema continua evoluindo sem quebrar (schema compatível, operação simples).
Cada uma se traduz em RNF e em QAS. Sem QAS, a escolha de padrão é opinião.

## 2. Modelo de dados e armazenamento
| Pergunta | Por que importa | Padrões |
|---|---|---|
| Relacional ou documento? | Relações e integridade versus agregados com leitura por chave | Modelo relacional normalizado; documento com agregado |
| Leitura ou escrita dominante? | Define índice e motor de armazenamento | B-tree para leitura e transação; LSM-tree para escrita intensiva |
| Consulta analítica? | Varredura de grandes volumes não deve competir com a transação | Separar carga analítica (réplica, armazém colunar, lakehouse) |
| Dado quente e frio? | Custo e latência | Camadas de armazenamento, política de retenção da spec |

## 3. Replicação
| Modelo | Quando | Risco principal |
|---|---|---|
| Líder único, réplicas assíncronas | Leitura escalada, custo moderado | Atraso de réplica (replication lag): leitura pode não ver a escrita recente |
| Líder único, réplica síncrona | Não perder dado confirmado | Latência de escrita e disponibilidade dependem da réplica |
| Múltiplos líderes | Escrita em várias regiões | Conflito de escrita; exige regra de resolução |
| Sem líder (quórum) | Alta disponibilidade com falhas parciais | Leituras obsoletas; ajuste de quórum |

Decisão: qual atraso de leitura a spec aceita? Esse número define o modelo de replicação. Leitura que precisa de "o que acabei de escrever" vai ao líder ou usa consistência de sessão.

## 4. Particionamento (sharding)
- Por faixa de chave: bom para consultas por intervalo; risco de ponto quente em chaves sequenciais.
- Por hash da chave: distribui a carga; perde consulta por intervalo.
- Por índice secundário: local (cada partição indexa a sua) ou global (consulta cruza partições, escrita mais cara).
- Regra: a chave de partição sai das consultas mais frequentes. Partição que exige consulta em todas as partições é um anti-padrão de escala.
- Rebalanceamento: definir como mover partições sem parar o serviço.

## 5. Transações e isolamento
| Nível | Fenômenos evitados | Custo |
|---|---|---|
| Read committed | Leitura suja | Baixo |
| Snapshot (leitura repetível) | Leitura não repetível, muitos fantasmas | Médio; versões de linha |
| Serializable | Write skew, anomalias de concorrência | Alto; locks ou detecção de conflito |

Pergunta de decisão: qual invariante de negócio pode ser violada por escritas concorrentes (estoque negativo, saldo duplo)? A resposta define o nível de isolamento ou um mecanismo explícito (update condicional, lock pessimista, versão otimista). Nível de isolamento alto em todo o sistema é o caminho mais caro de performance.

## 6. Consistência
- **Eventual:** aceitável quando a spec declara a janela (SLO de atualidade).
- **Consistência de sessão:** o usuário vê a própria escrita.
- **Causal:** eventos relacionados são vistos na ordem causal.
- **Linearizável:** cada operação parece instantânea. Custo alto; use só onde a invariante exige.
Pergunta: a spec declara a consistência exigida por cada operação? Se não declara, é `DA-xxx` pendente.

## 7. Transações entre serviços e mensageria
- **Transactional outbox** (microservices.io): a mensagem é gravada na mesma transação do dado. Um publicador lê a tabela e publica. Garante que evento só existe se o dado existe.
- **Transaction log tailing** ou **Change Data Capture (CDC):** lê o log de transações do banco. Menos carga na aplicação; depende de acesso ao log.
- **Polling publisher:** consulta periódica da tabela de outbox. Simples; latência maior.
- **Saga:** sequência de transações locais com compensação em caso de falha. Escolha entre orquestração (um coordenador) e coreografia (eventos entre serviços).
- **Idempotent consumer:** registra as mensagens processadas e ignora repetições. Obrigatório com entrega pelo menos uma vez.
- **Ordenação:** garantida só por partição ou chave. Não existe ordenação global barata.

## 8. Event sourcing e CQRS
- **Event sourcing:** o estado é derivado de uma sequência de eventos. Útil para auditoria e reconstrução. Custo: evolução de eventos, snapshots, reprocessamento.
- **CQRS:** modelos separados para escrita e leitura. Leitura otimizada sem competir com a escrita. Custo: consistência eventual entre os dois lados.
- Adotar só com QAS que exija um dos dois (auditoria, leitura de alta vazão com modelo diferente, reconstrução). Sem isso, é complexidade sem retorno.

## 9. Processamento em lote e em fluxo
| Modelo | Quando | Padrões |
|---|---|---|
| Lote (batch) | Dado completo, latência de horas aceitável | Janela de processamento, reprocessamento idempotente por partição |
| Fluxo (stream) | Latência de segundos ou minutos | Fila de eventos, processamento por janela, estado local com checkpoint |
| Lambda | Precisa de resposta rápida e de recálculo completo | Duas camadas (lote e fluxo), custo de manter duas lógicas |
| Kappa | Um só caminho baseado em log | Reprocessamento lendo o log de novo; exige log com retenção suficiente |
| Medalhão (bronze, prata, ouro) | Camadas de qualidade do dado em armazém ou lakehouse | Dado bruto preservado, dado limpo, dado de consumo |

Pergunta de decisão: o reprocessamento é necessário e com que janela? Ele define retenção do log e idempotência do processamento.

## 10. Evolução de esquema
- Compatibilidade retroativa: o leitor novo lê o dado antigo.
- Compatibilidade progressiva: o leitor antigo lê o dado novo.
- Regra prática: campo novo opcional com valor padrão; nunca renomear ou mudar tipo no mesmo campo.
- Registro de schemas com validação de compatibilidade no CI (ver fitness functions).
- Migração de dados em etapas: expand (adicionar), migrate (copiar e validar), contract (remover). Cada etapa é reversível.

## 11. Falhas e tempo
- Timeouts sempre definidos e alinhados com o orçamento de latência do QAS.
- Relógios não são confiáveis entre máquinas: ordenação por timestamp exige cuidado; prefira sequência ou versão.
- Detecção de falha é imprecisa: retentativas com limite e backoff, idempotência.

## 12. Privacidade em dados intensivos
Cópias de dado (réplica, cache, lakehouse, log de eventos, backup) são todas dado pessoal quando contêm identificador. Cada cópia entra no inventário da LGPD com retenção e controle de acesso. Retenção que vale para a tabela principal também vale para as cópias. Para o detalhamento, ver `lgpd-privacy-review`.

## Como registrar
No 03-architecture.md, a seção "Dados e consistência" responde, para cada entidade e operação relevante: modelo de armazenamento, replicação e atraso aceito, chave de partição, nível de isolamento ou mecanismo para invariante, consistência exigida, padrão de mensageria e idempotência, e estratégia de evolução de esquema. Cada resposta cita o QAS que a motiva.
