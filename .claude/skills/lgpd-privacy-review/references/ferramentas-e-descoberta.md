# Ferramentas de descoberta e verificação

| Finalidade | Ferramenta | Uso |
|---|---|---|
| PII no código, testes e documentos | `scanner.py` da harness | Bloqueia CPF, CNPJ, cartão e e-mail reais no commit, no CI e no 06 |
| Descoberta de dado pessoal em bancos e logs | Microsoft Presidio | Detecção por entidade (nome, e-mail, CPF) com score |
| Classificação em nuvem | Amazon Macie, Google Cloud DLP, Azure Purview | Varredura de buckets e bancos |
| Catálogo de dados | OpenMetadata, DataHub | Campos, classes, donos e linhagem |
| Anonimização estatística | ARX, Amnesia | k-anonimato e análise de risco de reidentificação |
| Geração de massa sintética | Faker, factories do repositório | Teste sem dado real |
| Gestão de solicitações | Fluxo com prazo e registro (sistema da empresa) | Atendimento dos direitos com prova |

## Limite
Ferramenta de descoberta acha o que tem padrão. Nome de pessoa em texto livre e dado implícito exigem revisão humana.
