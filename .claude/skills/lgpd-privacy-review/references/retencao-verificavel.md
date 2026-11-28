# Retenção verificável

Prazo que ninguém executa não é prazo. A retenção vale quando há rotina que elimina o dado, em cada cópia, e um teste que prova a eliminação.

## Os três componentes de cada cópia
1. **Prazo:** quanto tempo a cópia pode guardar o dado, sem passar do prazo do campo.
2. **Mecanismo:** o job, a expiração, a rotação ou a política que elimina. Sem mecanismo, o prazo é intenção.
3. **Teste:** `PRV-RET-NNN`, que faz o tempo passar (relógio injetado) e confere que o dado sumiu da cópia.

## Casos comuns
| Cópia | Mecanismo típico | Armadilha |
|---|---|---|
| Banco transacional | Job de expiração ou particionamento por data | Soft delete: a linha continua, só marcada |
| Log | Rotação com prazo curto (dias) | Log copiado para outro sistema e esquecido |
| Backup | Ciclo de backup com eliminação no ciclo | Restauração traz o dado eliminado de volta |
| Fila | Retenção de mensagem no broker | Mensagem reprocessada depois do prazo |
| Cache | TTL curto | Cache de borda que ignora o TTL |
| Réplica e analítico | Mesmo job da origem, replicado | Replicação que não propaga eliminação |
| Terceiro | Retenção contratual do provedor | Contrato sem prazo de eliminação |
| Modelo de IA | Treino sem dado pessoal, ou prazo de dado de treino | Dado de treino que vira parte do modelo |

## Eliminação e anonimização
Eliminar é remover. Anonimizar é transformar de forma irreversível (ver `pseudonimizacao-anonimizacao.md`). Marcar como inativo, ocultar na tela ou trocar o nome do campo não é eliminação.

## Teste de retenção
O teste injeta o tempo (relógio controlado), executa a rotina ou o ciclo, e confere a cópia. Para backup, confere a restauração. Para terceiro, confere o registro de eliminação ou o contrato.
