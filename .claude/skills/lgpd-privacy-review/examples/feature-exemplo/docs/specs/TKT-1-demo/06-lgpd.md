# 06 · Privacidade / LGPD — TKT-1-demo
**Aprovado por (G6):** · **Versão:** 1.0 · **Revisor:** lgpd-privacy-review

## Inventário por campo
| Campo | Classe | Finalidade | Base legal | Retenção | Fluxo |
|---|---|---|---|---|---|
| id_pedido | publico | identificar o pedido no cancelamento | execução de contrato | 5 anos | F-01 |
| id_cliente | pessoal | cancelar o pedido do cliente | execução de contrato | 5 anos | F-01 |
| data_cancelamento | pessoal | registrar o cancelamento para estorno e auditoria | cumprimento de obrigação legal ou regulatória | 5 anos | F-01 |
| contato_email | pessoal | enviar a confirmação do cancelamento | execução de contrato | 2 anos | F-02 |

## Fluxos
| Fluxo | Origem | Destino | Cruza fronteira | Controle |
|---|---|---|---|---|
| F-01 | API de cancelamento | banco transacional | não | autorização por objeto no servidor |
| F-02 | serviço de cancelamento | provedor de e-mail transacional | sim | contrato de operador e TLS |

## Cópias
| Campo | Tipo de cópia | Local | Retenção | Mecanismo de eliminação | Teste |
|---|---|---|---|---|---|
| id_cliente | base | banco transacional | 5 anos | job de expiração do banco | PRV-RET-001 |
| id_cliente | log | stack de logs | 30 dias | rotação do stack de logs | PRV-RET-002 |
| id_cliente | backup | backups diários | 5 anos | eliminação por ciclo de backup | PRV-RET-003 |
| data_cancelamento | base | banco transacional | 5 anos | job de expiração do banco | PRV-RET-001 |
| contato_email | base | banco transacional | 2 anos | job de expiração do banco | PRV-RET-004 |
| contato_email | terceiro | provedor de e-mail transacional | 90 dias | retenção contratual do provedor | PRV-RET-004 |

## Finalidades e bases
Todas as finalidades usam base de contrato ou obrigação legal. Não há tratamento com base em consentimento nesta feature.

## Direitos do titular (art. 18)
| Direito | Capacidade | Endpoint ou processo | Teste | Justificativa |
|---|---|---|---|---|
| confirmação da existência de tratamento | sim | GET /titular/confirmacao | PRV-DIR-01 | |
| acesso | sim | GET /titular/dados | PRV-DIR-02 | |
| correção | sim | PATCH /titular/dados | PRV-DIR-03 | |
| anonimização, bloqueio ou eliminação de dados desnecessários, excessivos ou tratados em desconformidade | sim | processo de eliminação do DPO | PRV-DIR-04 | |
| portabilidade | sim | GET /titular/exportacao (JSON) | PRV-DIR-05 | |
| eliminação dos dados tratados com consentimento | sim | não se aplica: sem tratamento por consentimento | PRV-DIR-06 | não aplicável nesta feature |
| informação sobre compartilhamento | sim | GET /titular/compartilhamento | PRV-DIR-07 | |
| informação sobre a possibilidade de não consentir | sim | texto na política de privacidade | PRV-DIR-08 | |
| revogação do consentimento | sim | não se aplica: sem tratamento por consentimento | PRV-DIR-09 | não aplicável nesta feature |

## Consentimento
Não se aplica nesta feature.

## Decisão automatizada (art. 20)
Nenhuma decisão automatizada que afete o titular.

| Decisão | Critérios informados | Revisão humana |
|---|---|---|

## Operadores
| Operador | Papel | Dados | Contrato | Transferência internacional | Mecanismo art. 33 |
|---|---|---|---|---|---|
| provedor de e-mail transacional | operador | contato_email | sim | não | n/a |

## Pseudonimização e anonimização
| Campo | Técnica | Tipo | Reversível | Risco de reidentificação | Teste |
|---|---|---|---|---|---|
| id_cliente (em logs) | tokenização | pseudonimização | sim | médio | PRV-LOG-001 |

## LINDDUN (ameaças de privacidade)
| ID | Fluxo | Categoria | Controle | Teste |
|---|---|---|---|---|
| AMEA-P-001 | F-02 | Disclosure of information | contato_email não aparece em log | PRV-LOG-001 |
| AMEA-P-002 | F-01 | Linkability | id_cliente tokenizado em logs | PRV-LOG-001 |

## Incidentes
Procedimento: triagem pelo time de segurança; comunicação ao DPO no mesmo dia da triagem. O prazo de comunicação à ANPD segue a regulamentação vigente e é decidido pelo DPO. Tratamento e registro pela skill incident-response (docs/incidentes/).

## RIPD
RIPD necessário: não. Nenhum gatilho presente: sem dado sensível, de menor, decisão automatizada, modelo de IA ou larga escala.
RIPD concluído: n/a.

## Larga escala
não

## Aprovação do DPO
Sem dado sensível ou de menor nesta feature: aprovação não exigida.

## Registro de atividades (art. 37)
Ver docs/privacidade/registro-atividades.md.
