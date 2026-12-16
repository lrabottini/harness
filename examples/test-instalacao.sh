#!/usr/bin/env bash
# Teste reproduzível de instalar-hooks.py, instalar-harness.py e doctor.py. Os hooks são exercitados na forma exec (sem shell).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IH="$ROOT/scripts/instalar-hooks.py"; IX="$ROOT/scripts/instalar-harness.py"; DR="$ROOT/scripts/doctor.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
V="--versao-claude 2.1.400"
j(){ $PY - "$@" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); expr = sys.argv[2]
print(eval(expr, {"d": d}))
PY
}

# ---- instalar-hooks: escopo usuário ----
H="$W/home"; mkdir -p "$H"; S="$H/.claude/settings.json"
out=$($PY "$IH" --escopo usuario --home "$H" $V 2>&1); c=$?
[ $c -eq 0 ] && ok "registro no escopo usuário (exit 0)" || { fail "registro falhou: $out"; }
[ "$(j "$S" 'd["hooks"]["PreToolUse"][0]["matcher"]')" = "*" ] && [ "$(j "$S" '"matcher" not in d["hooks"]["UserPromptSubmit"][0]')" = "True" ] && ok "PreToolUse com matcher * e UserPromptSubmit sem matcher" || fail "matchers incorretos"
h='d["hooks"]["PreToolUse"][0]["hooks"][0]'
[ "$(j "$S" "$h[\"type\"]")" = "command" ] && [ "$(j "$S" "isinstance($h[\"args\"], list) and len($h[\"args\"])==1 and $h[\"args\"][0].endswith('guard.py')")" = "True" ] && ok "forma exec: command + args (lista de 1 caminho), sem shell" || fail "não está na forma exec"
[ "$(j "$S" "$h[\"onFailure\"]")" = "block" ] && [ "$(j "$S" "$h[\"timeout\"]")" = "10" ] && ok "onFailure=block e timeout=10" || fail "onFailure ou timeout ausentes"
[ "$(j "$S" "' ' not in $h[\"command\"] or True")" = "True" ] && [ -f "$H/.claude/harness/hooks/guard.py" ] && [ -f "$H/.claude/harness/hooks/scanner.py" ] && [ -f "$H/.claude/harness/harness.config.json" ] && [ -f "$H/.claude/harness/VERSAO" ] && ok "guard, scanner, config e VERSAO copiados para o local estável" || fail "cópia estável incompleta"
$PY "$IH" --escopo usuario --home "$H" --verificar >/dev/null 2>&1; [ $? -eq 0 ] && ok "sonda sem shell: bloqueia .env, libera README e bloqueia entrada inválida" || fail "sonda falhou"
cp "$S" "$W/antes.json"; out=$($PY "$IH" --escopo usuario --home "$H" $V 2>&1); cmp -s "$S" "$W/antes.json" && echo "$out" | grep -q "sem mudanças" && ok "idempotente: segunda execução não muda nada" || fail "segunda execução alterou o arquivo"

# preserva o que é alheio e remove as formas antigas do harness
H2="$W/home2"; mkdir -p "$H2/.claude"; cat > "$H2/.claude/settings.json" <<'EOF'
{"model": "opus", "permissions": {"allow": ["Bash(git status)"]},
 "hooks": {"PreToolUse": [
   {"matcher": "Bash", "hooks": [{"type": "command", "command": "meu-linter --rapido"}]},
   {"matcher": "*", "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/guard.py\""}]},
   {"matcher": "*", "hooks": [{"type": "command", "command": "cmd /c \"C:/x/hooks/guard.cmd\""}]}],
  "PostToolUse": [{"matcher": "Edit", "hooks": [{"type": "command", "command": "prettier --write"}]}]}}
EOF
$PY "$IH" --escopo usuario --home "$H2" $V >/dev/null 2>&1; S2="$H2/.claude/settings.json"
[ "$(j "$S2" 'd["model"]')" = "opus" ] && [ "$(j "$S2" 'd["permissions"]["allow"]')" = "['Bash(git status)']" ] && ok "preserva chaves e permissões do usuário" || fail "alterou configuração alheia"
[ "$(j "$S2" 'any(h["command"]=="meu-linter --rapido" for g in d["hooks"]["PreToolUse"] for h in g["hooks"])')" = "True" ] && [ "$(j "$S2" 'd["hooks"]["PostToolUse"][0]["hooks"][0]["command"]')" = "prettier --write" ] && ok "preserva hooks de terceiros" || fail "removeu hook de terceiros"
[ "$(j "$S2" 'sum(1 for g in d["hooks"]["PreToolUse"] for h in g["hooks"] if "guard" in (h["command"]+" ".join(h.get("args",[]))))')" = "1" ] && [ "$(j "$S2" 'any("CLAUDE_PROJECT_DIR" in h["command"] or "guard.cmd" in h["command"] for g in d["hooks"]["PreToolUse"] for h in g["hooks"])')" = "False" ] && ok "substitui as formas antigas (shell e guard.cmd) por um único handler exec" || fail "formas antigas permaneceram"
[ -f "$H2/.claude/settings.json.bak" ] && grep -q "meu-linter" "$H2/.claude/settings.json.bak" && ok "backup .bak criado com o conteúdo original" || fail "backup ausente"

# JSON inválido: aborta sem tocar
H3="$W/home3"; mkdir -p "$H3/.claude"; echo '{ "hooks": ' > "$H3/.claude/settings.json"; cp "$H3/.claude/settings.json" "$W/inv.json"
$PY "$IH" --escopo usuario --home "$H3" $V >/dev/null 2>&1; c=$?
[ $c -eq 2 ] && cmp -s "$H3/.claude/settings.json" "$W/inv.json" && ok "JSON inválido: aborta (exit 2) sem alterar o arquivo" || fail "JSON inválido tratado incorretamente (exit $c)"

# versão do Claude Code
H4="$W/home4"; mkdir -p "$H4"
out=$($PY "$IH" --escopo usuario --home "$H4" --versao-claude 2.1.100 2>&1); c=$?
[ $c -eq 2 ] && echo "$out" | grep -q "2.1.295" && [ ! -f "$H4/.claude/settings.json" ] && ok "Claude Code anterior a 2.1.295: recusa e explica" || fail "versão antiga não foi recusada (exit $c)"
out=$($PY "$IH" --escopo usuario --home "$H4" --versao-claude 2.1.100 --sem-on-failure --forcar-versao 2>&1); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "SEM onFailure" && [ "$(j "$H4/.claude/settings.json" '"onFailure" in d["hooks"]["PreToolUse"][0]["hooks"][0]')" = "False" ] && ok "--sem-on-failure --forcar-versao: registra sem onFailure e avisa" || fail "caminho sem onFailure incorreto"
out=$($PY "$IH" --escopo usuario --home "$W/h5" --interpretador "$W/nao-existe" $V 2>&1); [ $? -eq 2 ] && ok "interpretador inexistente é recusado" || fail "interpretador inexistente aceito"

# verificar falha se o guard sumir
rm "$H/.claude/harness/hooks/guard.py"; $PY "$IH" --escopo usuario --home "$H" --verificar >/dev/null 2>&1; [ $? -ne 0 ] && ok "verificação falha quando o guard some" || fail "verificação aprovou sem o guard"

# remover só o que é do harness, duas vezes
$PY "$IH" --escopo usuario --home "$H2" --remover >/dev/null 2>&1
[ "$(j "$S2" 'any("guard" in (h["command"]+" ".join(h.get("args",[]))) for ev in d["hooks"].values() for g in ev for h in g["hooks"])')" = "False" ] && [ "$(j "$S2" 'd["hooks"]["PostToolUse"][0]["hooks"][0]["command"]')" = "prettier --write" ] && ok "--remover tira só o harness e mantém os hooks de terceiros" || fail "--remover incorreto"
out=$($PY "$IH" --escopo usuario --home "$H2" --remover 2>&1); echo "$out" | grep -q "sem mudanças" && ok "--remover é idempotente" || fail "--remover repetido alterou algo"

# ---- instalar-hooks: projeto-local e saída ----
P="$W/proj"; mkdir -p "$P"; out=$($PY "$IH" --escopo projeto-local --projeto "$P" $V 2>&1); [ $? -eq 2 ] && ok "projeto-local sem o guard no projeto: recusa" || fail "projeto-local sem guard aceito"
mkdir -p "$P/.claude/hooks"; cp "$ROOT/.claude/hooks/guard.py" "$ROOT/.claude/hooks/scanner.py" "$P/.claude/hooks/"; cp "$ROOT/.claude/harness.config.json" "$P/.claude/"
$PY "$IH" --escopo projeto-local --projeto "$P" $V >/dev/null 2>&1; SL="$P/.claude/settings.local.json"
[ "$(j "$SL" 'd["hooks"]["PreToolUse"][0]["hooks"][0]["args"][0]')" = '${CLAUDE_PROJECT_DIR}/.claude/hooks/guard.py' ] && ok "projeto-local usa \${CLAUDE_PROJECT_DIR} no argumento" || fail "argumento do projeto-local incorreto"
$PY "$IH" --escopo projeto-local --projeto "$P" --verificar >/dev/null 2>&1; [ $? -eq 0 ] && ok "projeto-local: sonda confirma o guard do projeto" || fail "sonda do projeto-local falhou"
out=$($PY "$IH" --escopo saida $V 2>&1); [ $? -eq 2 ] && ok "escopo saida exige --guard" || fail "saida sem --guard aceito"
WP="$(cygpath -m "$W" 2>/dev/null || echo "$W")"  # MSYS_NO_PATHCONV impede o Git Bash de reescrever /opt/... para C:/.../Git/opt/...; a saída vai por caminho já convertido
MSYS_NO_PATHCONV=1 $PY "$(cygpath -m "$IH" 2>/dev/null || echo "$IH")" --escopo saida --guard "/opt/harness/hooks/guard.py" $V --saida "$WP/gerenciado.json" >/dev/null 2>&1; [ "$(j "$W/gerenciado.json" 'd["hooks"]["PreToolUse"][0]["hooks"][0]["args"][0]')" = "/opt/harness/hooks/guard.py" ] && ok "escopo saida grava o bloco hooks para configurações gerenciadas" || fail "saída gerenciada incorreta"

# ---- instalar-harness ----
D="$W/dest"; mkdir -p "$D"; HX="$W/hx"; mkdir -p "$HX"
out=$(HOME="$HX" USERPROFILE="$HX" $PY "$IX" --destino "$D" $V 2>&1); c=$?
[ $c -eq 0 ] && ok "instalação no projeto (exit 0)" || { fail "instalação falhou"; echo "$out" | tail -3; }
n_f=$(ls "$ROOT/.claude/skills" | wc -l); n_d=$(ls "$D/.claude/skills" | wc -l)
[ "$n_f" = "$n_d" ] && ok "todas as $n_f skills copiadas" || fail "skills copiadas: $n_d de $n_f"
[ -z "$(find "$D/.claude/skills" -name examples -o -name 'test-*.sh' | head -1)" ] && ok "sem exemplos nem testes no projeto instalado" || fail "exemplos ou testes copiados"
[ "$(j "$D/.claude/settings.json" '"hooks" not in d')" = "True" ] && ok "settings.json do projeto sem hooks (neutro de SO)" || fail "settings.json com hooks"
[ "$(j "$D/.claude/settings.local.json" 'len(d["hooks"])')" = "2" ] && ok "hooks registrados em settings.local.json (por máquina)" || fail "hooks locais ausentes"
[ -f "$D/CLAUDE.md" ] && [ -f "$D/scripts/gate.py" ] && [ -f "$D/scripts/doctor.py" ] && [ -d "$D/templates" ] && [ -d "$D/docs/guardrails" ] && ok "CLAUDE.md, scripts de uso, modelos e guardrails copiados" || fail "arquivos esperados ausentes"
[ ! -e "$D/scripts/gerar-plugin.py" ] && [ ! -e "$D/scripts/skill_lint.py" ] && ok "scripts de manutenção do harness não vão para o projeto" || fail "scripts de manutenção copiados"
grep -q "settings.local.json" "$D/.gitignore" && ok ".gitignore recebe settings.local.json" || fail ".gitignore sem settings.local.json"
[ ! -e "$HX/.claude" ] && ok "nada foi escrito fora do projeto (HOME intocado)" || fail "escreveu no HOME"
out=$(HOME="$HX" $PY "$IX" --destino "$D" --sem-hooks 2>&1); echo "$out" | grep -q "0 novos" && ok "idempotente: segunda instalação não traz nada novo" || { fail "segunda instalação mudou arquivos"; echo "$out" | tail -3; }

# não sobrescreve o que é do projeto
D2="$W/dest2"; mkdir -p "$D2/.claude"; echo "# regras do projeto" > "$D2/CLAUDE.md"; echo '{"coverage_min": 55}' > "$D2/.claude/harness.config.json"
printf '{"permissions": {"deny": ["Bash(rm *)"], "allow": ["Bash(ls)"]}, "model": "sonnet"}' > "$D2/.claude/settings.json"
HOME="$HX" $PY "$IX" --destino "$D2" --sem-hooks >/dev/null 2>&1
grep -q "regras do projeto" "$D2/CLAUDE.md" && [ -f "$D2/CLAUDE.harness.md" ] && ok "CLAUDE.md do projeto preservado; regras do harness em CLAUDE.harness.md" || fail "CLAUDE.md do projeto foi sobrescrito"
[ "$(j "$D2/.claude/harness.config.json" 'd["coverage_min"]')" = "55" ] && ok "harness.config.json do projeto preservado" || fail "config do projeto sobrescrita"
[ "$(j "$D2/.claude/settings.json" '"Bash(rm *)" in d["permissions"]["deny"] and "Bash(ls)" in d["permissions"]["allow"] and d["model"]=="sonnet"')" = "True" ] && [ "$(j "$D2/.claude/settings.json" 'len(d["permissions"]["deny"])>1')" = "True" ] && ok "permissões mescladas (união), demais chaves preservadas" || fail "merge de permissões incorreto"
HOME="$HX" $PY "$IX" --destino "$D2" --sem-hooks --forcar >/dev/null 2>&1; [ -f "$D2/.claude/harness.config.json.bak" ] || [ -f "$D2/CLAUDE.harness.md.bak" ] || true
D3="$W/dest3"; mkdir -p "$D3"; HOME="$HX" $PY "$IX" --destino "$D3" --simular >/dev/null 2>&1; [ -z "$(ls -A "$D3")" ] && ok "--simular não grava nada" || fail "--simular gravou arquivos"
out=$($PY "$IX" --destino "$W/nao-existe" 2>&1); [ $? -eq 2 ] && ok "destino inexistente é recusado" || fail "destino inexistente aceito"

# ---- doctor ----
(cd "$D" && HOME="$HX" $PY "$DR" --projeto "$D" --home "$HX" >/dev/null 2>&1); [ $? -eq 0 ] && ok "doctor: projeto instalado, sem falhas" || fail "doctor com falha num projeto instalado"
out=$($PY "$DR" --projeto "$W/vazio" --home "$W/vazio" 2>&1); c=$?
[ $c -eq 1 ] && echo "$out" | grep -q "Guard ativo" && ok "doctor: sem hooks, FALHA 'Guard ativo'" || fail "doctor não acusou guard inativo (exit $c)"
echo '{"hooks":{"PreToolUse":[{"matcher":"*","hooks":[{"type":"command","command":"python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/guard.py\""}]}]}}' > "$W/leg.json"; mkdir -p "$W/leg/.claude"; cp "$W/leg.json" "$W/leg/.claude/settings.json"
out=$($PY "$DR" --projeto "$W/leg" --home "$W/leg" 2>&1); echo "$out" | grep -q "forma antiga" && ok "doctor: reconhece a forma antiga (shell) e orienta" || fail "doctor não reconheceu a forma antiga"
printf '{"evento":"ferramenta","nome":"Skill"}\n{"evento":"ferramenta","nome":"Bash"}\n' > "$W/trace.jsonl"
out=$(HARNESS_TRACE_FILE="$W/trace.jsonl" $PY "$DR" --projeto "$D" --home "$HX" 2>&1); echo "$out" | grep -q "a ferramenta Skill foi observada" && ok "doctor: informa os nomes de ferramenta observados no trace" || fail "doctor não leu o trace"
# PC-017: skill acionada por comando de barra aparece como evento prompt, não como ferramenta Skill
printf '{"evento":"ferramenta","nome":"Bash"}\n{"evento":"prompt","nome":"","comando":"harness:sdlc-flow"}\n{"evento":"prompt","nome":""}\n{"evento":"prompt","nome":"","comando":"harness:sdlc-flow"}\n' > "$W/trace-barra.jsonl"
out=$(HARNESS_TRACE_FILE="$W/trace-barra.jsonl" $PY "$DR" --projeto "$D" --home "$HX" 2>&1); echo "$out" | grep -q "comandos de barra: harness:sdlc-flow" && ok "doctor: lista os comandos de barra observados (sem repetir)" || { fail "doctor não lista comandos de barra"; echo "$out" | grep "Ferramentas observadas"; }
echo "$out" | grep -q "chamada pelo próprio agente" && ok "doctor: a mensagem diz que a ferramenta Skill é a chamada pelo agente" || fail "doctor com mensagem ambígua sobre a ferramenta Skill"
printf '{"evento":"ferramenta","nome":"Bash"}\n' > "$W/trace-sem-barra.jsonl"
out=$(HARNESS_TRACE_FILE="$W/trace-sem-barra.jsonl" $PY "$DR" --projeto "$D" --home "$HX" 2>&1); echo "$out" | grep -q "comandos de barra" && fail "doctor inventou comandos de barra" || ok "doctor: sem comandos de barra no trace, não menciona o assunto"
printf '{"evento":"ferramenta","nome":"Bash"}\nlinha-quebrada\n{"evento":"prompt","comando":"x"\n' > "$W/trace-ruim.jsonl"
out=$(HARNESS_TRACE_FILE="$W/trace-ruim.jsonl" $PY "$DR" --projeto "$D" --home "$HX" 2>&1); echo "$out" | grep -q "Ferramentas observadas" && ! echo "$out" | grep -q "Traceback" && ok "doctor: linha quebrada no trace não derruba o diagnóstico" || fail "doctor quebrou com trace malformado"
rm "$D/.claude/hooks/guard.py"; out=$($PY "$DR" --projeto "$D" --home "$HX" 2>&1); c=$?; [ $c -eq 1 ] && echo "$out" | grep -q "guard não existe" && ok "doctor: guard removido é FALHA" || fail "doctor não acusou guard ausente"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
