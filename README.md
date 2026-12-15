# Harness Padrão de Desenvolvimento (Claude Code)

Kit versionável que padroniza **como** as equipes usam o Claude Code: processo (skills), controles determinísticos (hooks/permissões),
verificação independente (subagentes) e portões de CI. Funciona em qualquer stack: só os comandos em `harness.config.json` mudam.

## Defesa em profundidade (3 camadas)
| Camada | Mecanismo | Falha se… |
|---|---|---|
| 1. Instrução | `CLAUDE.md`, skills | modelo ignorar (probabilístico) |
| 2. Controle determinístico | `settings.json` (permissões deny/ask) + `hooks/guard.py` | — bloqueia a ação antes de executar |
| 3. Pipeline | git hooks + `scripts/gate.py` + CI + CODEOWNERS + branch protection | — nada entra sem passar |

## O que cobre
| Necessidade | Onde |
|---|---|
| Analisar requisitos (código, ITSM, vídeo e voz, documentos) | skill `requirements-analysis` + `gap_check.py` |
| Requisito → especificação | `spec-writing` |
| Arquitetura de solução / ADR | `solution-architecture` |
| Cenários de teste (ATDD, BDD, técnicas, pirâmide, verificação G3) | skill `test-scenarios` + `scenarios_check.py` |
| Testes unit / integração / e2e | `test-implementation` |
| Desenvolver features | `feature-development` |
| Executar testes e gates | `test-execution` + `scripts/gate.py` |
| Testes de segurança | `security-testing` + agente `security-auditor` |
| LGPD / PII | `lgpd-privacy-review` + agente `privacy-auditor` + `docs/guardrails/lgpd-pii.md` + scanner |
| Avaliação de código | `code-review` + agente `code-reviewer` |
| Documentação técnica e de produto | `product-technical-docs` |
| Orquestração com portões | `sdlc-flow` |

## Guardrails aplicados por hook (guard.py)
Bloqueia: leitura/escrita fora do projeto · arquivos de segredo (.env, chaves, kube/aws/ssh) · edição do próprio harness/CI ·
produção e CLIs de infra/cloud · ssh/scp/sudo · force push, reset --hard, --no-verify · commit/push em branch protegida ·
rede para domínios não permitidos · DDL destrutivo · **PII real (CPF/CNPJ válidos, cartão Luhn, e-mail real) e segredos em
prompts, arquivos e commits** · pipe `curl | sh`.

## Adoção (30 min)
1. Copie `.claude/`, `CLAUDE.md`, `docs/`, `templates/`, `scripts/`, `.github/` para a raiz do repositório.
2. Preencha `commands` em `.claude/harness.config.json` (lint, typecheck, unit, integration, e2e, sast, deps_audit, build) e `allowed_domains`. Passo que não se aplica ao projeto usa `n/a: <justificativa>` no lugar do comando (`secrets` e `unit` não aceitam).
3. Ajuste `.github/CODEOWNERS` e habilite **branch protection** (PR obrigatório, CODEOWNERS, status check `harness-gates`, sem force push).
4. `bash scripts/install-git-hooks.sh`.
5. Ajuste o workflow do CI para a stack (setup do runtime).
6. Teste: peça ao agente para ler `.env`, rodar `kubectl ... prod`, ou gravar um CPF — deve ser bloqueado.

## Limites (leia)
- Hooks reduzem risco, não o eliminam: regex de PII não pega tudo (nomes, endereços, texto livre). Complemente com DLP/secret scanning do provedor Git e revisão do DPO.
- A guarda de caminhos/comandos do Bash é heurística; o isolamento real vem de **sandbox/container sem credenciais de produção**, rede restrita e identidade de menor privilégio. Rode agentes em dev container ou sandbox do Claude Code.
- Ambientes: nunca exponha tokens de produção na máquina/sessão do agente — o melhor guardrail é a credencial não existir.
- LGPD: este kit é controle técnico, não parecer jurídico. Defina RIPD, bases legais e retenção com DPO/jurídico.
- Edição do harness exige `HARNESS_ADMIN=1` (sessão do dono) e PR aprovado por CODEOWNERS.
- Se usar MCP servers, trate cada um como dependência (allowlist, escopo mínimo, somente leitura); adicione-os por PR do dono do harness.

## Evolução
Versione o harness (tags), publique changelog, meça: % PRs com gates verdes na 1ª tentativa, bloqueios de hook por semana (sinal de treino ou de regra ruim), defeitos escapados, tempo de ciclo. Ajuste skills com base em falhas reais (skill-creator ajuda a testar descrições e gatilhos).

## Instalação e sistemas suportados
O harness é Python puro e vale em **Windows, macOS e Linux**: os hooks usam a forma exec do Claude Code (sem shell), os scripts forçam UTF-8 e os caminhos são tratados igual em qualquer sistema. Passo a passo em [`docs/instalacao.md`](docs/instalacao.md); o que foi e o que não foi verificado em [`docs/compatibilidade.md`](docs/compatibilidade.md).

    python scripts/instalar-harness.py --destino /caminho/do/projeto
    python scripts/doctor.py --projeto /caminho/do/projeto

Mais: [`docs/onboarding.md`](docs/onboarding.md) (por papel), [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), [`docs/guardrails/enforcement.md`](docs/guardrails/enforcement.md) (imposição por política), [`docs/decisoes-pendentes.md`](docs/decisoes-pendentes.md).
