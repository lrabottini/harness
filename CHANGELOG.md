# CHANGELOG do harness

## Não lançado
- `doctor.py` (**PC-017**): em "Ferramentas observadas", lista também os comandos de barra do trace (skills acionadas pelo usuário, que o guard registra como evento `prompt`) e diz que a ferramenta Skill é a "chamada pelo próprio agente". Antes a mensagem sugeria que skills não eram observadas. Linha quebrada no trace não derruba mais o diagnóstico. +4 casos em `examples/test-instalacao.sh` (2 falhavam antes).
- Guard: **opções globais do git antes do subcomando** (`git -C pasta push`, `-c k=v`, `--no-pager`, `--git-dir`) não escapam mais das regras de branch protegida (commit, merge e push); `git push --all` e `--mirror` passam a ser bloqueados. +13 casos em `examples/test-guard.sh` (os de bypass falhavam com o guard anterior). O defeito foi achado por uma sondagem manual e vale também para o plugin: precisa de nova versão.
- Guard (**PC-018**): a regra de push em branch protegida olha só os argumentos de cada `git push`, e não o texto inteiro do comando. Deixam de ser bloqueados o push de feature seguido de `gh pr create --base main` (em `;`, `&&` ou outra linha) e nomes como `feat/main-fix`; continuam bloqueados `origem:destino`, `+x`, `refs/heads/x` e `--delete` apontando para o branch protegido. +9 casos em `examples/test-guard.sh` (os de falso positivo falhavam com o guard anterior). Limites em `docs/guardrails/limites-do-guard.md`.
- Guard: o **branch principal é detectado** por `origin/HEAD` (`trunk`, `master` ou qualquer nome) e somado à lista `protected_branches`; commit, merge e push nele são bloqueados mesmo que o nome não esteja na lista. Leitura local, sem rede, com limite de 5 s; erro ou ausência de `origin/HEAD` nunca reduzem a proteção (vale a lista). +7 casos em `examples/test-guard.sh` (2 falhavam antes). Limites em `docs/guardrails/limites-do-guard.md`. Quem usa o guard instalado em `~/.claude/harness` precisa rodar `instalar-hooks.py` de novo para receber a mudança.
- `gate.py`: nova opção `--config <arquivo>` (e variável `HARNESS_GATE_CONFIG`) para usar uma configuração de gates diferente da padrão; a opção ganha da variável, caminho relativo conta a partir da raiz e arquivo inexistente é erro (exit 2). O repositório do harness passa a ter `.github/harness-gates.config.json`, que o `harness-gates` usa quando o arquivo existe: lint (`skill_lint` e `refs_check`), build (`compileall`), unit (`run-all-tests`) e secrets rodam de verdade, e os demais passos são `n/a` com justificativa. O arquivo não é copiado para os projetos que instalam o harness. +7 casos em `examples/test-gate.sh` (5 falhavam antes). `run-all-tests.py` não repassa `HARNESS_GATE_CONFIG` às baterias (no CI a variável vazava e quebrava `test-gate` e `test-git-hooks`; regressão em `test-runner.sh`).
- `gate.py`: passo que não se aplica ao projeto pode ser declarado `n/a: <justificativa>` em `commands`, em vez de comando. A dispensa aparece no resumo com o motivo, exige justificativa (mínimo de 10 caracteres) e não vale para `secrets` nem `unit`. Comando vazio continua reprovando em `--all`. Nova bateria `examples/test-gate.sh` (14 casos; 9 falhavam antes). A configuração distribuída (`harness.config.json`) não foi alterada: cada projeto declara os seus `n/a`.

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

**Correções antes do lançamento (higienização, 12/2026)**
A tag `v2.4.0` ainda não existe: estas correções entram na própria 2.4.0, e não numa 2.4.1. Foram achadas na primeira execução das baterias em Windows real (de 20 de 28 baterias passando para 28 de 28, 521 casos).
- **Guard:** projeto referido por nome curto 8.3 do Windows (ex.: `LUCIAN~1.RAB`, comum em `TEMP`) era tratado como "fora do projeto" e bloqueava a leitura dos próprios arquivos; a base do projeto agora é normalizada como o caminho candidato. Caminho realmente fora do projeto continua bloqueado. Regressão em `test-guard.sh` (PC-011).
- **Gerador de plugin:** `--versao` precisa ser SemVer. Um placeholder (`X.Y.Z`) foi publicado e instalado como versão do plugin porque o procedimento de release o trazia num bloco de comandos e nada o validava; o doc agora usa um exemplo concreto (PC-016). O marketplace gerado ganhou `description` e o README, a linha de instalação do plugin.
- **Testes no Git Bash/Windows:** quatro falsos positivos corrigidos sem afrouxar asserção (detecção de CRLF, caminhos MSYS, bash em `LOCALAPPDATA`, separador de caminho) (PC-012 a PC-015).
- **Limpeza:** `guard.cmd` removido de fato (o item acima já o declarava removido, mas o arquivo continuava rastreado e reprovava a governança); `.claude.zip` removido; `dublês-por-fronteira.md` renomeado para `dubles-por-fronteira.md` (nomes de arquivo só em ASCII).
- **Não verificado:** CI nos três sistemas (os workflows nunca rodaram com sucesso), Linux e macOS depois destas correções, e a publicação do plugin pelo workflow de release. O plugin publicado com a versão `X.Y.Z` precisa ser republicado como 2.4.0 depois do merge.

## 2.3.0
Skill `incident-response`; spec-driven development e Kiro em `requirements-analysis`; papercuts, evals de trajetória, linter de skills, telemetria de uso, `.mcp.json` bloqueado no plugin.
