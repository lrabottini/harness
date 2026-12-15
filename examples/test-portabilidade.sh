#!/usr/bin/env bash
# Portabilidade entre sistemas: (1) saída dos scripts com o console legado do Windows (cp1252) e I/O em UTF-8;
# (2) nenhum script depende de comando de SO; (3) arquivos de texto sem CRLF fora do que deve tê-lo.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python

# 1. todo script de linha de comando força saída UTF-8
# (sem case aqui: o bash 3.2 do macOS não lê case dentro de uma substituição de comando)
sem=$(for f in $(find "$ROOT/.claude/skills" "$ROOT/scripts" "$ROOT/.claude/hooks" -name '*.py' -path '*scripts/*' -o -name 'scanner.py' -o -path "$ROOT/scripts/*.py"| sort -u); do [ "${f##*/}" = "harness_traces.py" ] && continue; grep -q "_sys_utf8" "$f" || echo "$f"; done)
[ -z "$sem" ] && ok "todos os scripts de linha de comando forçam saída em UTF-8" || { fail "scripts sem saída UTF-8:"; echo "$sem" | head -5; }

# 2. execuções reais sob codificação legada: nenhuma pode lançar UnicodeEncodeError
leg(){ PYTHONUTF8=0 PYTHONIOENCODING=cp1252 "$@" 2>&1; }
roda(){ nome="$1"; shift; out=$(leg "$@"); if echo "$out" | grep -q "UnicodeEncodeError\|UnicodeDecodeError"; then fail "$nome quebra sob cp1252"; echo "$out" | tail -2; else ok "$nome sob cp1252 (acentos e setas)"; fi; }
SK="$ROOT/.claude/skills"
roda "gap_check"      $PY "$SK/requirements-analysis/scripts/gap_check.py" "$SK/requirements-analysis/examples/01-requirements.incomplete.md" --all
roda "skill_lint"     $PY "$ROOT/scripts/skill_lint.py" --root "$ROOT"
roda "refs_check"     $PY "$ROOT/scripts/refs_check.py" --root "$ROOT"
roda "incident_check" $PY "$SK/incident-response/scripts/incident_check.py" --root "$SK/incident-response/examples/projeto-incompleto" --today 2026-12-05 --all
roda "papercut_check" $PY "$SK/harness-feedback/scripts/papercut_check.py" --root "$SK/harness-feedback/examples/projeto-incompleto" --skills "$SK" --today 2026-12-05 --all
roda "retro_check"    $PY "$ROOT/scripts/retro_check.py" --root "$ROOT" --today 2026-12-05
roda "scanner (varredura)" $PY "$ROOT/.claude/hooks/scanner.py" --help
roda "skill_eval"     $PY "$ROOT/scripts/skill_eval.py" --todas --runs "$ROOT/evals/runs"

# 3. o guard escreve o bloqueio em bytes UTF-8 mesmo com stderr legado
msg=$(printf '%s' '{"hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":".env"}}' | PYTHONUTF8=0 PYTHONIOENCODING=cp1252 CLAUDE_PROJECT_DIR="$(mktemp -d)" HARNESS_TRACE_FILE=/dev/null $PY "$ROOT/.claude/hooks/guard.py" 2>&1 >/dev/null); c=$?
echo "$msg" | grep -q "BLOQUEADO" && ok "guard bloqueia e escreve a mensagem acentuada sob cp1252" || fail "guard sob cp1252 não produziu a mensagem"

# 4. nada de CRLF em scripts que o shell lê; arquivos .cmd, se existirem, precisam de CRLF
# (Python em vez de grep: o Git Bash descarta o CR do padrão e casa tudo, e o grep -P não existe no macOS)
crlf=$($PY -c "
import glob,sys
r=sys.argv[1]
for g in ('scripts/*.py','.claude/hooks/*.py','examples/*.sh'):
    for f in sorted(glob.glob(r+'/'+g)):
        if b'\r' in open(f,'rb').read(): print(f)" "$ROOT" | tr -d '\r' | head -3)
[ -z "$crlf" ] && ok "scripts .py e .sh sem CRLF" || { fail "CRLF em arquivo que não deve ter:"; echo "$crlf"; }
[ -f "$ROOT/.gitattributes" ] && grep -q "eol=lf" "$ROOT/.gitattributes" && ok ".gitattributes fixa o fim de linha" || fail ".gitattributes ausente ou sem regra de fim de linha"

# 5. nenhum script do harness (runtime) depende de ferramenta de SO
dep=$(grep -nE "os\.system\(|shell=True.*(ls|cat|grep|sed|awk|rm|cp|mv)\b|\"(bash|sh|cmd|powershell)\"" "$ROOT"/.claude/hooks/*.py "$ROOT"/.claude/skills/*/scripts/*.py 2>/dev/null | head -3)
[ -z "$dep" ] && ok "scripts de runtime sem os.system nem comandos de SO embutidos" || { fail "dependência de SO em script de runtime:"; echo "$dep"; }
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
