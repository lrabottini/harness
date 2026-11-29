# Telemetria de uso e trajetória (guard)

O guard registra eventos de trajetória num arquivo local, para medir o uso das skills e avaliar se o agente as segue. O registro é **local por padrão** e **não contém conteúdo**.

## O que é registrado
| Campo | Conteúdo |
|---|---|
| ts, sessao, versao | Horário; **hash** do identificador da sessão (10 caracteres); versão do plugin |
| evento | prompt, ferramenta, skill, skill_md, verificador, subagente, bloqueio |
| nome | Nome da ferramenta, da skill, do verificador ou do subagente |
| comando, categoria | Nome do comando de barra digitado (`/skill`), ou categoria do bloqueio (ex.: "Bash: requisição para domínio não permitido") |

## O que nunca é registrado
Texto do prompt, argumentos de comando, conteúdo de arquivo, caminhos do projeto, nome ou identificação de pessoa. O teste `examples/test-guard.sh` confere isso: um comando, um prompt e um conteúdo de arquivo contendo marcadores sentinela não podem aparecer no registro.

## Onde fica
`%TEMP%\harness-trace.jsonl` (ou `HARNESS_TRACE_FILE`). Para os evals, use um arquivo por execução (`evals/README.md`). Esse arquivo não é versionado.

## Falha nunca altera decisão
Se o registro não puder ser gravado, o guard decide exatamente como decidiria sem ele (testado).

## Uso por equipe, nunca por pessoa
O registro não tem identidade, e as métricas (`scripts/skill_usage_report.py`) são por skill. Mesmo assim, uso agregado de uma equipe pequena pode permitir inferir hábitos de uma pessoa. **Não compare pessoas** a partir desses dados.

## Coleta central
Enviar o registro a um sistema central é uma decisão nova: passa pela `lgpd-privacy-review` e pelo DPO antes de ser feita (finalidade, retenção, acesso, e o que o hash de sessão permite ligar). Este documento descreve só a coleta local.

## Limites conhecidos
- O hook não sabe se o usuário digitou o comando da skill ou se o agente a escolheu: a ferramenta Skill é registrada como origem "agente", e o comando de barra como `comando` no prompt.
- Antes de confiar no relatório, confira no seu `harness-trace.jsonl` como a ferramenta de skill aparece na sua versão do Claude Code (campo `nome` dos eventos `ferramenta`).
