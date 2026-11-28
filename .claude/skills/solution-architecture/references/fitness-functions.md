# Fitness functions: regras de arquitetura como teste

Uma fitness function é uma verificação automática de uma propriedade arquitetural (Ford, Parsons e Kua, *Building Evolutionary Architectures*). A regra deixa de ser texto no documento e passa a falhar no CI quando é violada.

## Regras que o harness exige (quando aplicáveis)
| ID | Regra | Verificação |
|---|---|---|
| FF-001 | Camadas só dependem de camadas permitidas (ex.: domínio não depende de infraestrutura) | Análise de dependências entre pacotes |
| FF-002 | Serviço não acessa banco de outro serviço (Database per Service) | Lista de conexões e de esquemas por serviço |
| FF-003 | Dependência proibida não entra (ex.: biblioteca de acesso a dados no módulo de domínio) | Lista de proibição por módulo |
| FF-004 | Contrato compatível com a versão anterior | Diff de contrato (ex.: oasdiff, buf breaking, Schema Registry) |
| FF-005 | Nenhuma operação sem erro documentado e sem autenticação declarada | Varredura do contrato contra o modelo canônico |
| FF-006 | Logs não contêm campos marcados como pessoais na spec | Teste de amostra de log com dado sintético |
| FF-007 | Consumidor de mensagem é idempotente | Teste que entrega a mesma mensagem duas vezes |
| FF-008 | Limite de tamanho e de tempo em chamada externa | Varredura de configuração de cliente HTTP ou gRPC |

## Ferramentas por stack (detectadas em `03-stack-context.md`)
| Stack | Ferramenta | Exemplo de uso |
|---|---|---|
| Java | ArchUnit | Regras de pacote e de dependência como testes JUnit |
| .NET (C#) | NetArchTest, ArchUnitNET | Regras de namespace e de dependência como testes xUnit ou NUnit |
| JavaScript e TypeScript | dependency-cruiser | Regras de dependência em configuração, executadas no CI |
| Python | import-linter | Contratos de camada em configuração de projeto |
| Go | go-arch-lint ou testes de pacote | Regras de dependência entre pacotes |
| Contrato HTTP | oasdiff, Spectral | Compatibilidade e lint do OpenAPI |
| Contrato gRPC | buf breaking, buf lint | Compatibilidade do Protobuf |
| Contrato de evento | Schema Registry com modo de compatibilidade, AsyncAPI lint | Validação do schema antes de publicar |
| Qualquer | Testes de contrato consumer-driven (Pact e equivalentes) | Consumidor declara o que usa; provedor valida |

## Regras de escrita
- Cada regra tem ID (`FF-xxx`), origem (ADR ou QAS), e o arquivo de teste em `tests/architecture/`.
- Regra sem teste não é regra; é recomendação. O `check_handoff.py` confere que todo FF listado tem arquivo.
- Regra nova nasce com exceção explícita e data de revisão, nunca silenciada no código.
- Quem escreve a fitness function é a arquitetura. Quem executa é o CI. A correção do código que viola é do dono do código (feature-development).
