# Secure by Design: princípios de desenho

Secure by design (CISA e parceiros) é segurança no desenho, não depois. Os princípios são verificados no 05 e na arquitetura.

| Princípio | O que significa | Verificação |
|---|---|---|
| Secure por padrão | Configuração inicial é a mais segura | Config padrão de produção revisada |
| Menor privilégio | Cada componente e usuário tem só o necessário | Matriz de autorização; contas de serviço |
| Defesa em profundidade | Mais de um controle por ameaça | Ameaça com controle e caso, não só um |
| Falha fechada | Negar quando a verificação falha | Caso de abuso com serviço de autorização indisponível |
| Redução de superfície | Só as portas e endpoints necessários | Varredura de exposição; contrato |
| Mensagem de erro neutra | Não revelar estrutura interna | Caso que verifica o corpo de erro |
| Segredo fora do código | Gerenciado pelo cofre | Varredura de segredos; rotação |
| Dependências mínimas e atualizadas | Menos código de terceiro | SBOM; SCA |

## Relação com a arquitetura
Os princípios entram como critério de decisão nas ADRs (solution-architecture). O security-testing confere se a implementação os respeita.
