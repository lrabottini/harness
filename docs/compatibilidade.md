# Compatibilidade: o que foi verificado e o que não foi

Data da verificação: 2026-11-29. Produtos mudam: reconfira antes de depender de um detalhe. O `scripts/doctor.py` confere o que pode ser conferido na sua máquina.

## Verificado na documentação do Claude Code
| Item | Fonte | Observação |
|---|---|---|
| Handler de hook em forma exec (`command` + `args`, sem shell) | Referência de hooks | É a base do instalador |
| `onFailure: "block"` bloqueia a ação quando o hook não inicia, estoura o tempo ou sai com código inesperado | Referência de hooks (v2.1.295 ou superior) | Sem ele, qualquer falha é "erro não bloqueante" e a ação passa |
| Só o código de saída 2 bloqueia; qualquer outro é erro não bloqueante | Referência de hooks | O guard falha fechado: erro interno sai com 2 |
| `shell` aceita `bash` ou `powershell`; padrão `bash`, ou PowerShell no Windows sem Git Bash | Referência de hooks | Não se aplica à forma exec |
| `timeout` do hook de comando tem padrão de 600 s | Referência de hooks | O instalador define 10 s |
| Arquivos de configuração gerenciada por SO (macOS, Linux/WSL, Windows) e `managed-settings.d/` | Documentação de configurações gerenciadas | Ver `docs/guardrails/enforcement.md` |
| Chaves `allowManagedHooksOnly`, `allowManagedPermissionRulesOnly`, `strictKnownMarketplaces`, `enabledPlugins` | Documentação de configurações gerenciadas | |
| `claude plugin install\|update\|list\|enable\|disable\|uninstall` com `--scope user\|project\|local` | Referência da CLI de plugin | `update` por nome simples exige 2.1.246 ou superior |

## Observado em uso real (Windows)
| Item | Resultado |
|---|---|
| Matcher `*` no `PreToolUse` dispara para a ferramenta PowerShell | Confirmado: com matcher só de `Bash`, o `curl` pelo PowerShell passou |
| O alias `python3` da Microsoft Store existe, mas o launcher `py` não | Confirmado na máquina de teste |
| `/plugin marketplace add`, `/plugin install`, `/reload-plugins`, `/hooks` | Confirmado (a CLI interativa) |

## Verificado por teste automatizado, apenas em Linux (Ubuntu, Python 3.12)
- Todas as baterias do harness, o guard (inclusive a semântica de caminhos do Windows, simulada com `ntpath`), os instaladores e o doctor.
- Saída em UTF-8 sob a codificação legada do Windows (cp1252), simulada por variáveis de ambiente.

## NÃO verificado
| Item | Por que importa | Como verificar |
|---|---|---|
| Hook em forma exec num Windows real | É o caminho principal de registro; o que funcionou antes foi outra forma (`cmd /c`) | `python scripts/instalar-hooks.py --escopo usuario` e `python scripts/doctor.py`, depois um `curl` de teste pela sessão |
| Baterias em macOS e Windows reais | Só Linux foi executado | O workflow `harness-selftest.yml` roda nos três; os jobs de Windows e macOS são não bloqueantes até alguém confirmar |
| Nome da ferramenta de skill nos hooks (`Skill`) | O relatório de uso e os evals dependem | `doctor.py` lista os nomes observados no trace |
| Comandos `claude plugin marketplace ...` | A referência consultada documenta `plugin install` e `plugin update`, não o subcomando de marketplace | Use `/plugin marketplace add` dentro do Claude Code |
| Formato exato de `strictKnownMarketplaces` e a chave que liga o sandbox | O exemplo gerenciado deixa essas partes para a documentação | `/status` mostra o que valeu |
| Versão mínima da forma exec (`args`) | Só `onFailure` tem versão documentada (2.1.295) | O instalador exige 2.1.295 |
| Python abaixo de 3.12 | Só 3.12 foi usado | O doctor exige 3.9 ou superior, que é o piso de sintaxe usado |
