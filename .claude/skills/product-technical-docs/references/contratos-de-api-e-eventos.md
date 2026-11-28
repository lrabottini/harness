# Contratos de API e eventos

Contrato publicado é a referência para integradores. Quando não existe, o integrador infere o formato e quebra com a primeira mudança.

## Formatos
| Interface | Formato | Quando |
|---|---|---|
| API síncrona HTTP | OpenAPI 3.1 | Operações de requisição e resposta |
| Eventos e mensagens | AsyncAPI | Tópicos, filas, canais assíncronos |
| Estrutura de dados | JSON Schema | Mensagens e arquivos com formato fixo |

## Regras do harness
- Cada operação OP-xxx da spec tem entrada no contrato (`operationId` ou canal com o ID). O `docs_check.py` confere.
- Erros documentados com código estável (ver RFC 9457 em `feature-development`).
- Exemplos no contrato são sintéticos e validam contra o schema.
- Mudança de contrato segue a política de versão do feature-development.

Referências: especificação OpenAPI (OpenAPI Initiative), especificação AsyncAPI, JSON Schema (Austin Wright e colegas).
