# CHANGELOG do harness

## 2.4.0 (2026-11-29): agnóstico a sistema operacional, governança e revisões
**Portabilidade (Windows, macOS, Linux)**
- Hooks em **forma exec** (`command` + `args`, sem shell) com `onFailure: block`, registrados por `scripts/instalar-hooks.py` (escopos usuário, projeto-local e saída para configuração gerenciada). Removidos o `guard.cmd` e os hooks em forma shell do `settings.json` versionado.
- **Guard**: caminhos tratados por `ntpath` (independente de SO). Corrigido o defeito em que `.claude\`, `.kube\config`, `C:\...\.env`, UNC e `..\` não eram reconhecidos no Windows. +19 casos de semântica Windows.
- **UTF-8** forçado na saída de todos os scripts e na decodificação de subprocessos (antes `gap_check.py` e `security_check.py` quebravam por pipe no Windows).
- **Instaladores**: `instalar-harness.py` (projeto, nunca sobrescreve o que difere), `instalar-hooks.py`, `instalar-git-hooks.py` (substitui o `.sh`) e `doctor.py`.
- **Testes**: `run-all-tests.py` roda as baterias em qualquer SO com shims (`python3`, GNU sed no macOS); CI nos três sistemas; bateria de portabilidade sob cp1252.
- `gate.py` usa `sys.executable`; `.gitattributes` fixa o fim de linha; `skill_lint.py` recusa comando específico de SO.

**Governança e conteúdo**
- `governance_check.py`, `SECURITY.md`, `CONTRIBUTING.md`, `CODEOWNERS` com dono real, `docs/decisoes-pendentes.md`.
- Registro de **revisões de especialistas** (`review_status.py`): hash neutro de fim de linha; cobertura hoje 0%.
- Documentação: instalação, compatibilidade (verificado e não verificado), imposição por configuração gerenciada, onboarding por papel, protocolo de medição.
- Workflow de release do plugin (**não testado**).

## 2.3.0
Skill `incident-response`; spec-driven development e Kiro em `requirements-analysis`; papercuts, evals de trajetória, linter de skills, telemetria de uso, `.mcp.json` bloqueado no plugin.
