# Migrações com expand/contract

Migração destrutiva numa etapa só não tem volta e quebra a versão antiga que ainda roda. A regra é separar em três etapas, cada uma reversível.

## As três etapas
1. **Expand (expandir):** adiciona o que a versão nova precisa, sem remover nada. A versão antiga continua funcionando.
2. **Migrate (migrar):** preenche os dados novos (backfill em lotes, idempotente), e a aplicação passa a gravar nos dois lugares, e depois a ler do novo.
3. **Contract (contrair):** remove o antigo, só depois que nenhuma versão em execução usa.

Cada etapa é um deploy separado. Entre elas, espere o tempo suficiente para a versão antiga sair de circulação.

## Exemplo: renomear coluna
| Etapa | Ação | Reversível? |
|---|---|---|
| Expand | Adicionar `data_cancelamento_v2` | Sim: remover a coluna nova |
| Migrate | Backfill em lotes; gravar nas duas; ler da nova | Sim: voltar a ler da antiga |
| Contract | Remover `data_cancelamento` | **Não**: por isso só depois da validação |

## Regras
- **Backfill em lotes**, com pausa e idempotência. Evite locks longos em tabela grande.
- **Índice concorrente** quando o banco permitir, para não travar a escrita.
- **Sem `NOT NULL` novo** sem valor padrão ou backfill concluído.
- **Migração destrutiva** (DROP, RENAME, TRUNCATE) só na etapa contract, com aprovação explícita (`harness:contract-approved ADR-xxx`).
- **Plano de reversão** escrito antes: o que desfaz cada etapa e quanto tempo leva.
- **Dados de produção não entram no teste.** A migração é validada em base de paridade com dados sintéticos de volume equivalente.

## Checklist de migração
- [ ] Qual versão lê e escreve o quê, em cada etapa?
- [ ] O backfill é idempotente e interrompível?
- [ ] Quanto tempo de lock e de espera, medido em paridade?
- [ ] Como reverter cada etapa?
- [ ] Quem aprova a etapa contract?
