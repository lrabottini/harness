# 06 · Privacidade / LGPD — TKT-1-demo (rascunho)

## Inventário por campo
| Campo | Classe | Finalidade | Base legal | Retenção | Fluxo |
|---|---|---|---|---|---|
| id_cliente | pessoal | cancelar pedido | execução de contrato | 5 anos | F-01 |
| data_cancelamento | pessoal | estorno | execução de contrato | 2 anos | F-01 |
| saude_cliente | sensivel | recomendação | legítimo interesse | 5 anos | F-03 |
| contato_email | pessoal | confirmação | consentimento | 2 anos | F-02 |

## Fluxos
| Fluxo | Origem | Destino | Cruza fronteira | Controle |
|---|---|---|---|---|
| F-01 | API | banco | não | autorização |
| F-02 | serviço | provedor de e-mail | sim | TLS |
| F-03 | serviço | modelo de recomendação | sim | nenhum |

## Cópias
| Campo | Tipo de cópia | Local | Retenção | Mecanismo de eliminação | Teste |
|---|---|---|---|---|---|
| id_cliente | base | banco | 5 anos | job | PRV-RET-001 |
| id_cliente | log | stack de logs | 400 dias | rotação | PRV-RET-002 |
| data_cancelamento | base | banco | 2 anos | job | PRV-RET-001 |
| data_cancelamento | backup | backups | 5 anos | ciclo | |
| contato_email | terceiro | provedor | 90 dias | contrato | PRV-RET-004 |
| saude_cliente | modelo_ia | modelo de recomendação | 1 ano | - | PRV-RET-005 |

## Finalidades e bases
Tratamento de contato com base em consentimento sem registro de consentimento.

## Direitos do titular (art. 18)
| Direito | Capacidade | Endpoint ou processo | Teste | Justificativa |
|---|---|---|---|---|
| confirmação da existência de tratamento | sim | GET /titular/confirmacao | PRV-DIR-01 | |
| acesso | não | | | |
| correção | sim | PATCH /titular/dados | PRV-DIR-03 | |
| anonimização, bloqueio ou eliminação de dados desnecessários, excessivos ou tratados em desconformidade | sim | processo | PRV-DIR-04 | |
| eliminação dos dados tratados com consentimento | sim | processo | | |
| informação sobre compartilhamento | sim | GET /titular/compartilhamento | PRV-DIR-07 | |
| informação sobre a possibilidade de não consentir | sim | política | PRV-DIR-08 | |
| revogação do consentimento | sim | processo | PRV-DIR-09 | |

## Decisão automatizada (art. 20)
| Decisão | Critérios informados | Revisão humana |
|---|---|---|
| recomendação de produto | | não |

## Operadores
| Operador | Papel | Dados | Contrato | Transferência internacional | Mecanismo art. 33 |
|---|---|---|---|---|---|
| provedor de IA | operador | saude_cliente | sim | sim | - |

## Pseudonimização e anonimização
| Campo | Técnica | Tipo | Reversível | Risco de reidentificação | Teste |
|---|---|---|---|---|---|
| saude_cliente | agregação | anonimização | sim | baixo | |

## LINDDUN
| ID | Fluxo | Categoria | Controle | Teste |
|---|---|---|---|---|
| AMEA-P-001 | F-03 | Identifiability | | |

## Incidentes
Triagem pelo time técnico.

## RIPD
RIPD necessário: sim.
RIPD concluído: não.

## Larga escala
não

## Aprovação do DPO
Pendente.

## Registro de atividades (art. 37)
Ver docs/privacidade/registro-atividades.md.
