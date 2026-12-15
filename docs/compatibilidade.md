# Compatibilidade: o que foi verificado e o que não foi

Data da verificação: 2026-12-15 (Claude Code 2.1.337). Produtos mudam: reconfira antes de depender de um detalhe. O `scripts/doctor.py` confere o que pode ser conferido na sua máquina.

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

## Verificado por teste automatizado em runner real (GitHub Actions, Python 3.12)
Execução de referência: workflow `harness-selftest`, run 49609027976 (PR #9, 2026-12-15).

| Sistema | Baterias | Casos | Gera o plugin |
|---|---|---|---|
| Ubuntu | 28 de 28 | 521 | Sim (228 arquivos) |
| Windows (Server, Git Bash) | 28 de 28 | 522 | Sim (228 arquivos) |
| macOS (arm64, bash 3.2) | 28 de 28 | 521 | Sim (228 arquivos) |

Também verificado em Windows 11 real, na máquina de desenvolvimento: as 28 baterias, `claude plugin validate` do plugin gerado (sem avisos) e `claude plugin list` e `claude plugin marketplace list` (Claude Code 2.1.337).

O que a primeira execução em Windows e macOS reais revelou (todos corrigidos, com teste de regressão; ver PC-011 a PC-016):
- **Windows:** o guard tratava como "fora do projeto" um caminho com nome curto 8.3 (`LUCIAN~1.RAB`, comum em `TEMP`); o `bash` pode estar em `Program Files`, `Program Files (x86)` ou `LOCALAPPDATA`; o Git Bash descarta o CR de um argumento e reescreve caminhos `/opt/...`.
- **macOS:** o `wc -l` preenche a contagem com espaços; o bash 3.2 não lê `case` dentro de `$(...)`; o `sed` é o do BSD (o workflow instala `gnu-sed`).
- **Fila de runner:** o runner de macOS do GitHub já ficou 15 minutos sem ser alocado e o job foi cancelado sem executar nenhum passo (3 ocorrências observadas até hoje). Não é falha do código: reexecute o job.

Continuam sendo simulados, e não executados, em Linux: a semântica de caminhos do Windows no guard (`ntpath`) e a saída em UTF-8 sob a codificação legada (cp1252), por variáveis de ambiente.

## NÃO verificado
| Item | Por que importa | Como verificar |
|---|---|---|
| Hook em forma exec num Windows real | É o caminho principal de registro; o que funcionou antes foi outra forma (`cmd /c`) | `python scripts/instalar-hooks.py --escopo usuario` e `python scripts/doctor.py`, depois um `curl` de teste pela sessão |
| Estabilidade do job de macOS no CI | Passou 28 de 28 uma vez; a fila de runner cancelou outras tentativas | Observar mais execuções; o job segue não bloqueante (`continue-on-error`) até ficar estável |
| Guard ativo numa sessão real do Claude Code no Windows | A sonda sem shell passa em runner e na máquina de desenvolvimento, mas o doctor ainda não registrou o guard numa sessão | `python scripts/instalar-hooks.py --escopo usuario`, `python scripts/doctor.py` e um `curl` de teste |
| Nome da ferramenta de skill nos hooks (`Skill`) | O relatório de uso e os evals dependem | `doctor.py` lista os nomes observados no trace |
| Comandos `claude plugin marketplace ...` | A referência consultada documenta `plugin install` e `plugin update`, não o subcomando de marketplace | Use `/plugin marketplace add` dentro do Claude Code |
| Formato exato de `strictKnownMarketplaces` e a chave que liga o sandbox | O exemplo gerenciado deixa essas partes para a documentação | `/status` mostra o que valeu |
| Versão mínima da forma exec (`args`) | Só `onFailure` tem versão documentada (2.1.295) | O instalador exige 2.1.295 |
| Python abaixo de 3.12 | Só 3.12 foi usado | O doctor exige 3.9 ou superior, que é o piso de sintaxe usado |
