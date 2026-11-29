# Imposição: do aviso ao bloqueio real

O guard é uma rede de segurança (ver `limites-do-guard.md`). O que **impede** de verdade vem de camadas que o agente e o dev não conseguem desligar sozinhos. Este documento organiza as camadas e traz o que foi verificado na documentação do Claude Code (2026-11-29).

## Camadas
| Camada | O que garante | Quem consegue desligar | Estado |
|---|---|---|---|
| Guard (hook em exec, `onFailure=block`) | Barra o erro comum e acidental; falha fechada | O dev, editando as configurações dele | Implementado |
| Permissões `deny` do `settings.json` | Recusa determinística de leitura, rede e comandos listados | O dev, se não houver política gerenciada | Implementado no modo projeto; o plugin não as distribui |
| Hooks do git (`instalar-git-hooks.py`) | Barra commit com segredo ou gate vermelho, mesmo sem agente | O dev (`--no-verify`) | Implementado |
| CI e proteção de branch | Barra o merge: o que importa é o servidor | Só quem administra o repositório | Implementado; depende da organização |
| **Configurações gerenciadas** | Fixa hooks, permissões e plugins pela organização | Só o administrador do dispositivo | **Modelo pronto; precisa ser implantado** |
| Sandbox e lista de domínios de rede | Impede a saída de rede mesmo por script ou interpretador | Só a política | Chaves a confirmar |

## Configurações gerenciadas (verificado)
Arquivo `managed-settings.json` no diretório do sistema:
| SO | Caminho |
|---|---|
| macOS | `/Library/Application Support/ClaudeCode/managed-settings.json` |
| Linux e WSL | `/etc/claude-code/managed-settings.json` |
| Windows | `C:\Program Files\ClaudeCode\managed-settings.json` (o caminho antigo em `ProgramData` não é mais lido) |

Também há o diretório `managed-settings.d/` (arquivos `*.json` mesclados em ordem alfabética; use prefixos como `10-` e `20-`), o registro do Windows em `HKCU\SOFTWARE\Policies\ClaudeCode` e a política por MDM no macOS. Valores simples: o arquivo posterior vence. **Listas** (como `permissions.deny` e `sandbox.network.allowedDomains`): as listas se somam, sem duplicatas.

Chaves que importam aqui: `allowManagedHooksOnly` (bloqueia hooks de usuário, projeto e plugin, exceto os de plugins forçados por `enabledPlugins`), `allowManagedPermissionRulesOnly` (ignora regras de permissão de usuário e projeto), `strictKnownMarketplaces` (restringe de onde plugins podem vir; lista vazia bloqueia todos) e `enabledPlugins`.

## Como implantar o guard por política
1. Escolha o diretório do guard no dispositivo (ex.: `C:\ProgramData\harness\hooks`, `/opt/harness/hooks`). Copie `guard.py` e `scanner.py` para lá (com a ferramenta de gestão de dispositivos que vocês já usam).
2. Gere o bloco de hooks com o caminho certo de cada SO:

       python scripts/instalar-hooks.py --escopo saida --guard "/opt/harness/hooks/guard.py" --interpretador /usr/bin/python3 --saida 10-harness-hooks.json

3. Combine com `docs/guardrails/managed-settings.exemplo.json` (permissões `deny` e `allowManagedHooksOnly`) em `managed-settings.d/`.
4. Em uma máquina, rode `/status` no Claude Code para confirmar que a política valeu, e `python scripts/doctor.py` para a sonda.

O interpretador do guard por política é um caminho fixo por SO, definido por quem administra os dispositivos: por isso o instalador tem o escopo `saida`.

## O que ainda não está provado
- Que a forma exec funciona no Windows real (ver `compatibilidade.md`).
- O formato exato de `strictKnownMarketplaces` e a chave que liga o sandbox: o exemplo não os inclui para não inventar. Consulte a documentação de configurações gerenciadas.
