# Contratos e compatibilidade

Um contrato (API, evento, arquivo, schema) é promessa a quem já consome. Mudá-lo sem cuidado quebra outro time em produção, mesmo que o teste local passe.

## Mudanças compatíveis e quebras
| Mudança | Classificação | Ação |
|---|---|---|
| Adicionar campo opcional na resposta | Compatível | Declarar; consumidor ignora o que não conhece |
| Adicionar operação nova | Compatível | Declarar e documentar |
| Adicionar valor a enumeração | Compatível se o consumidor tolera valor desconhecido | Confirmar com consumidores |
| Remover campo | **Quebra** | Deprecar antes; remover numa versão nova |
| Tornar campo obrigatório | **Quebra** | Mesmo tratamento |
| Mudar tipo ou formato | **Quebra** | Campo novo com outro nome |
| Mudar semântica de erro (código ou condição) | **Quebra** | ADR e comunicação aos consumidores |
| Renomear | **Quebra** | Alias temporário e deprecação |
| Mudar ordem de mensagens ou garantia de entrega | **Quebra** de comportamento | Só com CR e ADR |

O `dev_check.py` sinaliza as quebras óbvias (campo removido, tipo mudado, `required` adicionado). A classificação final é de quem conhece os consumidores.

## Versionamento e deprecação
- **Versão nova** para quebra. Mantenha a antiga funcionando até os consumidores migrarem.
- **Deprecação** com prazo: anunciar, marcar no contrato, medir uso, e só então remover.
- Prazo mínimo e quem decide são registrados no ADR de quebra (ver `templates/adr.md`).

## Teste de contrato antes de mudar
Antes de mudar, rode os testes de contrato dos consumidores conhecidos. Se não houver, a mudança é tratada como quebra por padrão.

## Consistência entre formatos
Quando o contrato existe em mais de um formato (OpenAPI e código, Protobuf e schema), a mudança é feita em todos, e a verificação é de compatibilidade no CI (ver `solution-architecture/references/fitness-functions.md`).
