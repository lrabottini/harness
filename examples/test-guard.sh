#!/usr/bin/env bash
# Teste reproduzível do guard: decisões de bloqueio e liberação, falha fechada, e o registro de trajetória
# (sem conteúdo e sem nunca alterar a decisão).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
G="$ROOT/.claude/hooks/guard.py"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
export CLAUDE_PROJECT_DIR="$W/proj"; mkdir -p "$CLAUDE_PROJECT_DIR"
export HARNESS_TRACE_FILE="$W/trace.jsonl" TEMP="$W" TMPDIR="$W"
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
run(){ printf '%s' "$1" | python3 "$G" >/dev/null 2>&1; echo $?; }
exp(){ r=$(run "$2"); [ "$r" = "$3" ] && ok "$1 -> $r" || fail "$1 -> $r (esperado $3)"; }

exp "ler .env bloqueia"                '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":".env"}}' 2
exp "ler README libera"                '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"README.md"}}' 0
# regressão: projeto referido por nome curto 8.3 (Windows) não pode virar "fora do projeto" (realpath expande o nome, a base não)
LONGO="$W/projeto-com-nome-longo"; mkdir -p "$LONGO"
CURTO=$(python3 -c "
import ctypes,sys
try:
    b=ctypes.create_unicode_buffer(1024); ctypes.windll.kernel32.GetShortPathNameW(sys.argv[1],b,1024); print(b.value)
except Exception: pass" "$LONGO" 2>/dev/null | tr -d '\r')
if [ -n "$CURTO" ] && [ "$CURTO" != "$(python3 -c 'import sys,os;print(os.path.realpath(sys.argv[1]))' "$LONGO" | tr -d '\r')" ]; then
  r=$(printf '%s' '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"README.md"}}' | CLAUDE_PROJECT_DIR="$CURTO" python3 "$G" >/dev/null 2>&1; echo $?)
  [ "$r" = "0" ] && ok "projeto em nome curto 8.3: ler README libera -> $r" || fail "projeto em nome curto 8.3 tratado como fora do projeto -> $r (esperado 0)"
  r=$(printf '%s' '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"../fora.txt"}}' | CLAUDE_PROJECT_DIR="$CURTO" python3 "$G" >/dev/null 2>&1; echo $?)
  [ "$r" = "2" ] && ok "projeto em nome curto 8.3: caminho fora do projeto continua bloqueado -> $r" || fail "projeto em nome curto 8.3 liberou caminho fora -> $r (esperado 2)"
else ok "sem nome curto 8.3 neste sistema: regressão não se aplica"; fi
exp "curl externo (Bash) bloqueia"     '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"curl -s https://example.org"}}' 2
exp "curl externo (PowerShell) bloqueia" '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"PowerShell","tool_input":{"command":"curl.exe -s https://example.org"}}' 2
exp "localhost libera"                 '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"curl -s http://localhost:8080/health"}}' 0
exp "force push bloqueia"              '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"git push --force origin main"}}' 2
exp "caminho fora do projeto bloqueia" '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/etc/passwd"}}' 2
exp "entrada inválida bloqueia (falha fechada)" 'isto nao e json' 2
exp "entrada vazia bloqueia (falha fechada)" '' 2
exp "ferramenta desconhecida libera"   '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"FerramentaNova","tool_input":{}}' 0

# cobertura de PowerShell, ofuscação trivial e código inline (achados da sonda de contorno)
PS(){ printf '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"PowerShell","tool_input":{"command":%s}}' "$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$1")"; }
BA(){ printf '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":%s}}' "$(python3 -c 'import json,sys;print(json.dumps(sys.argv[1]))' "$1")"; }
exp "type .env bloqueia (PowerShell)"            "$(PS 'type .env')" 2
exp "Get-Content .env bloqueia"                  "$(PS 'Get-Content .env')" 2
exp "gc .env bloqueia (alias)"                   "$(PS 'gc .env')" 2
exp "Copy-Item .env bloqueia"                    "$(PS 'Copy-Item .env x.txt')" 2
exp "iwr externo bloqueia (alias)"               "$(PS 'iwr https://example.org')" 2
exp "irm externo bloqueia (alias)"               "$(PS 'irm https://example.org')" 2
exp "Invoke-RestMethod externo bloqueia"         "$(PS 'Invoke-RestMethod https://example.org')" 2
exp "curl com aspas vazias bloqueia"             "$(BA 'c""url https://example.org')" 2
exp ".env com aspas vazias bloqueia"             "$(BA "cat .e''nv")" 2
exp "crase do PowerShell bloqueia"               "$(PS 'cu`rl.exe https://example.org')" 2
exp "python inline com urlopen externo bloqueia" "$(BA "python -c \"import urllib.request as u;u.urlopen('https://example.org')\"")" 2
exp "node inline com fetch externo bloqueia"     "$(BA "node -e \"fetch('https://example.org')\"")" 2
exp "inline com rede e destino em variável bloqueia" "$(BA "python -c \"import requests;requests.get(url)\"")" 2
exp "base64 canalizado para shell bloqueia"      "$(BA 'echo Y3VybA== | base64 -d | sh')" 2
exp "-EncodedCommand bloqueia"                   "$(PS 'powershell -EncodedCommand AAAA')" 2
exp "iex bloqueia"                               "$(PS 'something | iex')" 2
# sem exagero: o uso legítimo continua liberado
exp "Get-Content README.md libera"               "$(PS 'Get-Content README.md')" 0
exp "type README.md libera"                      "$(PS 'type README.md')" 0
exp "iwr em localhost libera"                    "$(PS 'iwr http://localhost:8080/health')" 0
exp "python inline sem rede libera"              "$(BA "python -c \"print(1+1)\"")" 0
exp "python inline com rede em localhost libera" "$(BA "python -c \"import urllib.request as u;u.urlopen('http://localhost:8080')\"")" 0
exp "Get-Content .env.example libera"            "$(PS 'Get-Content .env.example')" 0

# semântica de caminhos do Windows (o projeto é C:\...): igual em qualquer SO, porque o guard usa ntpath
WP='C:\Users\dev\proj'
J(){ python3 -c 'import json,sys;print(json.dumps({"session_id":"w","hook_event_name":"PreToolUse","tool_name":sys.argv[1],"tool_input":json.loads(sys.argv[2])}))' "$1" "$2"; }
wexp(){ r=$(CLAUDE_PROJECT_DIR="$WP" python3 "$G" <<<"$(J "$2" "$3")" >/dev/null 2>&1; echo $?); [ "$r" = "$4" ] && ok "Windows: $1 -> $r" || fail "Windows: $1 -> $r (esperado $4)"; }
wexp "Read de arquivo comum no projeto libera"          Read '{"file_path":"C:\\Users\\dev\\proj\\src\\app.py"}' 0
wexp "Read ignorando maiúsculas na unidade e no caminho" Read '{"file_path":"c:\\users\\DEV\\Proj\\readme.md"}' 0
wexp "Read de .env aninhado com barras invertidas"       Read '{"file_path":"C:\\Users\\dev\\proj\\src\\.env"}' 2
wexp "Read de .kube\\config"                             Read '{"file_path":"C:\\Users\\dev\\proj\\.kube\\config"}' 2
wexp "Read de .env.example libera"                       Read '{"file_path":"C:\\Users\\dev\\proj\\.env.example"}' 0
wexp "Read fora do projeto"                              Read '{"file_path":"C:\\Users\\dev\\outro\\a.txt"}' 2
wexp "Read de caminho UNC"                               Read '{"file_path":"\\\\servidor\\share\\x.txt"}' 2
wexp "Read com .. que escapa"                            Read '{"file_path":"src\\..\\..\\fora.txt"}' 2
wexp "Read relativo comum libera"                        Read '{"file_path":"src\\modulo\\a.py"}' 0
wexp "Write em .claude\\ (harness) bloqueia"             Write '{"file_path":"C:\\Users\\dev\\proj\\.claude\\settings.json","content":"{}"}' 2
wexp "Write em CLAUDE.md em minúsculas bloqueia"         Write '{"file_path":"C:\\Users\\dev\\proj\\claude.md","content":"x"}' 2
wexp "Write em .github\\workflows bloqueia"              Write '{"file_path":"C:\\Users\\dev\\proj\\.github\\workflows\\ci.yml","content":"x"}' 2
wexp "Write de código comum libera"                      Write '{"file_path":"C:\\Users\\dev\\proj\\src\\app.py","content":"print(1)"}' 0
wexp "PowerShell: Get-Content dentro do projeto libera"  PowerShell '{"command":"Get-Content C:\\Users\\dev\\proj\\src\\a.txt"}' 0
wexp "PowerShell: Get-Content em C:\\Windows bloqueia"   PowerShell '{"command":"Get-Content C:\\Windows\\System32\\drivers\\etc\\hosts"}' 2
wexp "PowerShell: Get-Content com ..\\.. bloqueia"      PowerShell '{"command":"Get-Content ..\\..\\outro\\a.txt"}' 2
wexp "PowerShell: type .kube\\config bloqueia"           PowerShell '{"command":"type .kube\\config"}' 2
wexp "PowerShell: .aws\\credentials bloqueia"            PowerShell '{"command":"Get-Content $HOME\\.aws\\credentials"}' 2
wexp "PowerShell: caminho UNC bloqueia"                  PowerShell '{"command":"Get-Content \\\\servidor\\share\\segredo.txt"}' 2

# trajetória: eventos esperados
rm -f "$HARNESS_TRACE_FILE"
run '{"session_id":"s2","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"/proj/.claude/skills/spec-writing/SKILL.md"}}' >/dev/null
run '{"session_id":"s2","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"python .claude/skills/spec-writing/scripts/spec_check.py docs/x/02-spec.md"}}' >/dev/null
run '{"session_id":"s2","hook_event_name":"PreToolUse","tool_name":"Skill","tool_input":{"skill":"requirements-analysis"}}' >/dev/null
run '{"session_id":"s2","hook_event_name":"PreToolUse","tool_name":"Task","tool_input":{"subagent_type":"code-reviewer","prompt":"revise"}}' >/dev/null
run '{"session_id":"s2","hook_event_name":"UserPromptSubmit","prompt":"/sdlc-flow implemente a feature"}' >/dev/null
for e in '"evento": "skill_md", "nome": "spec-writing"' '"evento": "verificador", "nome": "spec_check"' '"evento": "skill", "nome": "requirements-analysis"' '"evento": "subagente", "nome": "code-reviewer"' '"comando": "sdlc-flow"'; do
  grep -qF "$e" "$HARNESS_TRACE_FILE" && ok "trace registra: $e" || fail "trace sem: $e"
done

# privacidade: nenhum conteúdo no trace
rm -f "$HARNESS_TRACE_FILE"
run '{"session_id":"s3","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"echo SEGREDO_NO_COMANDO_XYZ"}}' >/dev/null
run '{"session_id":"s3","hook_event_name":"UserPromptSubmit","prompt":"minha senha secreta PROMPT_SECRETO_XYZ"}' >/dev/null
run '{"session_id":"s3","hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{"file_path":"a.txt","content":"CONTEUDO_SECRETO_XYZ"}}' >/dev/null
if grep -q "XYZ" "$HARNESS_TRACE_FILE" 2>/dev/null; then fail "trace vazou conteúdo do usuário"; else ok "trace não contém comando, prompt nem conteúdo de arquivo"; fi
grep -q "sessao" "$HARNESS_TRACE_FILE" && ! grep -q '"s3"' "$HARNESS_TRACE_FILE" && ok "id de sessão gravado só como hash" || fail "id de sessão em claro ou ausente"

# falha de escrita do trace nunca muda a decisão
mkdir -p "$W/diretorio-no-lugar-do-arquivo"
r=$(HARNESS_TRACE_FILE="$W/diretorio-no-lugar-do-arquivo" run '{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":".env"}}')
[ "$r" = "2" ] && ok "trace impossível de gravar: bloqueio preservado" || fail "falha de trace alterou decisão de bloqueio ($r)"
r=$(HARNESS_TRACE_FILE="$W/diretorio-no-lugar-do-arquivo" run '{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"README.md"}}')
[ "$r" = "0" ] && ok "trace impossível de gravar: liberação preservada" || fail "falha de trace alterou decisão de liberação ($r)"
# branch principal detectado por origin/HEAD (nome fora da lista protected_branches) e fallback para a lista
GIT=(git -c user.name=teste -c user.email=teste@example.com)
BARE="$W/origem.git"; SEED="$W/semente"; CLONE="$W/clone"; SOLO="$W/solo"
git init -q --bare "$BARE" && git -C "$BARE" symbolic-ref HEAD refs/heads/trunk
git init -q "$SEED" && git -C "$SEED" checkout -q -b trunk && "${GIT[@]}" -C "$SEED" commit -q --allow-empty -m inicial \
  && git -C "$SEED" remote add origin "$BARE" && git -C "$SEED" push -q origin trunk 2>/dev/null
git clone -q "$BARE" "$CLONE" 2>/dev/null
git init -q "$SOLO" && git -C "$SOLO" checkout -q -b main && "${GIT[@]}" -C "$SOLO" commit -q --allow-empty -m inicial
bash_in(){ printf '{"session_id":"s1","hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"%s"}}' "$2" | CLAUDE_PROJECT_DIR="$1" python3 "$G" >/dev/null 2>&1; echo $?; }
[ "$(git -C "$CLONE" branch --show-current)" = "trunk" ] && ok "preparo: clone com origin/HEAD apontando para trunk" || fail "preparo do clone falhou"
r=$(bash_in "$CLONE" "git commit -m x"); [ "$r" = "2" ] && ok "commit direto no branch principal detectado (trunk, fora da lista) bloqueia -> $r" || fail "commit em trunk liberado -> $r (esperado 2)"
git -C "$CLONE" checkout -q -b feat/x
r=$(bash_in "$CLONE" "git commit -m x"); [ "$r" = "0" ] && ok "commit em branch de feature libera -> $r" || fail "commit em feature bloqueado -> $r (esperado 0)"
r=$(bash_in "$CLONE" "git push origin trunk"); [ "$r" = "2" ] && ok "push para o branch principal detectado bloqueia -> $r" || fail "push para trunk liberado -> $r (esperado 2)"
r=$(bash_in "$CLONE" "git push origin feat/x"); [ "$r" = "0" ] && ok "push de branch de feature libera -> $r" || fail "push de feature bloqueado -> $r (esperado 0)"
r=$(bash_in "$SOLO" "git commit -m x"); [ "$r" = "2" ] && ok "sem remoto: a lista protected_branches continua valendo (main bloqueia) -> $r" || fail "sem remoto, commit em main liberado -> $r (esperado 2)"
git -C "$SOLO" checkout -q -b trunk
r=$(bash_in "$SOLO" "git commit -m x"); [ "$r" = "0" ] && ok "sem remoto, nome fora da lista não é inventado (trunk libera) -> $r" || fail "sem remoto, trunk bloqueado -> $r (esperado 0)"
# PC-018: o alvo do push é o que está nos argumentos do git push, não qualquer menção ao branch protegido no comando
git -C "$CLONE" checkout -q feat/x 2>/dev/null
push_libera(){ r=$(bash_in "$CLONE" "$2"); [ "$r" = "0" ] && ok "$1 libera -> $r" || fail "$1 bloqueado -> $r (esperado 0)"; }
push_bloqueia(){ r=$(bash_in "$CLONE" "$2"); [ "$r" = "2" ] && ok "$1 bloqueia -> $r" || fail "$1 liberado -> $r (esperado 2)"; }
push_libera "push de feature seguido de gh pr create --base main (;)" "git push -u origin feat/x ; gh pr create --base main"
push_libera "push de feature seguido de gh pr create --base main (&&)" "git push origin feat/x && gh pr create --base main --head feat/x"
push_libera "push de feature, quebra de linha e menção a main" "git push origin feat/x\ngh pr create --base main"
push_libera "push de feature cujo nome contém main como parte (feat/main-fix)" "git push origin feat/main-fix"
push_bloqueia "push com refspec HEAD:trunk" "git push origin HEAD:trunk"
push_bloqueia "push com o branch principal com +" "git push origin +trunk"
push_bloqueia "push do refs/heads/main" "git push origin refs/heads/main"
push_bloqueia "remoção do branch principal" "git push --delete origin trunk"
push_bloqueia "push de feature e depois push do principal no mesmo comando" "git push origin feat/x && git push origin main"
# opções globais do git antes do subcomando (git -C x push, git -c k=v push) não podem escapar da regra
push_bloqueia "push do principal com git -C" "git -C $CLONE push origin trunk"
push_bloqueia "push do principal com git -c" "git -c user.name=x push origin trunk"
push_bloqueia "push do principal com --no-pager" "git --no-pager push origin trunk"
push_bloqueia "push do principal com --git-dir=" "git --git-dir=$CLONE/.git push origin trunk"
push_bloqueia "push do principal com --git-dir e valor separado" "git --git-dir $CLONE/.git push origin trunk"
push_bloqueia "push do principal com -C e caminho entre aspas" "git -C '$CLONE' push origin trunk"
push_libera "push de feature com git -C seguido de --base main" "git -C $CLONE push origin feat/x ; gh pr create --base main"
push_bloqueia "push de todos os branches (--all)" "git push --all origin"
push_bloqueia "push espelho (--mirror)" "git push --mirror origin"
push_bloqueia "push --all com git -C" "git -C $CLONE push --all origin"
push_libera "push de tags (--tags) não é push de todos os branches" "git push --tags origin"
git -C "$CLONE" checkout -q trunk
r=$(bash_in "$CLONE" "git -c user.name=x commit -m y"); [ "$r" = "2" ] && ok "commit com git -c no branch principal bloqueia -> $r" || fail "commit com git -c no principal liberado -> $r (esperado 2)"
r=$(bash_in "$CLONE" "git --no-pager merge feat/x"); [ "$r" = "2" ] && ok "merge com --no-pager no branch principal bloqueia -> $r" || fail "merge com --no-pager no principal liberado -> $r (esperado 2)"
git -C "$CLONE" checkout -q feat/x
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
