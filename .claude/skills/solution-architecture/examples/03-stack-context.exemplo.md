# Contexto do projeto (inventário automático)

Gerado por `scan_stack.py` sobre `pagamentos`. Somente metadados e palavras-chave.

| Categoria | Tecnologia | Evidência (arquivos) | Ocorrências | Confiança |
|---|---|---|---|---|
| Banco de dados | SQL Server | `Pagamentos.csproj`, `src/Services/Cobranca.cs` | 2 | alta |
| Mensageria | Kafka | `Pagamentos.csproj` | 1 | alta |
| Protocolo | SOAP | `src/Services/OrdemSoap.wsdl` | 1 | alta |
| Runtime | .NET | `Pagamentos.csproj` | 1 | alta |
| Container | Docker | `Dockerfile` | 1 | média |
| Orquestração | Kubernetes | `k8s/deploy.yaml` | 1 | média |

## Versões detectadas
- Versão .NET: `net8.0` (`Pagamentos.csproj`)

## Lacunas de contexto (perguntar ao time)
- **Autenticação:** Como os usuários e serviços se autenticam?
- **Banco de dados:** Qual SGBD, versão e edição estão em produção? Há réplicas?
