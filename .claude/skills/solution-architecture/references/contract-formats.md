# Formatos de contrato por família de interface

A spec descreve o modelo canônico (operações, mensagens, erros, efeitos, idempotência, garantias, versão). A arquitetura escolhe o formato e produz o artefato. A escolha é justificada pelo ecossistema existente e pelas restrições, não pela moda.

| Família | Formatos candidatos | Observação |
|---|---|---|
| Requisição e resposta em HTTP | OpenAPI, RAML, API Blueprint, TypeSpec, Smithy | OpenAPI é o mais comum; TypeSpec e Smithy geram OpenAPI |
| RPC binário | Protocol Buffers (gRPC), Smithy, Thrift | Bom para desempenho e tipagem forte |
| SOAP e XML corporativo | WSDL com XSD | Frequentemente imposto por parceiro ou legado; a restrição fica na RC |
| Consulta flexível | GraphQL SDL | Exige controle de custo e profundidade das consultas |
| Eventos e mensagens | AsyncAPI com Avro, Protobuf ou JSON Schema para o payload | O formato do payload deve ser o mesmo que o registro de schemas usa |
| Lote e transferência de arquivo | JSON Schema, XSD, layout posicional documentado, CSV com cabeçalho validado | Definir codificação, delimitador, rejeição e reprocessamento |
| Persistência | DDL versionado, ferramenta de migração (Flyway, Liquibase, EF Migrations, Alembic) | A migração é reversível ou tem plano de correção |
| Interface humana | Protótipo navegável e especificação de estados e validações | Não é contrato de máquina; o modelo canônico cobre o comportamento |
| Terceiro | Documentação do fornecedor, contrato do fornecedor, mock local | Registrar limites, falhas, SLA e versões suportadas |
| Legado sem contrato | Engenharia reversa documentada, marcada com confiança baixa | Vira requisito de documentação e de teste de caracterização |

## Regras de conformidade
- Cada operação do modelo canônico existe no artefato com o mesmo nome, parâmetros, erros e exemplo.
- Erros seguem um modelo padrão. Para HTTP, pode ser RFC 9457 (Problem Details). Para outros formatos, mapeie o mesmo conteúdo.
- Mudança que quebra compatibilidade (remover campo, tornar obrigatório, mudar tipo ou semântica de erro) exige ADR e plano de versionamento.
- O artefato é validado pelo lint do formato escolhido, se a equipe tiver um. Se não tiver, a validação é feita pelo modelo canônico.
