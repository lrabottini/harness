#!/usr/bin/env bash
# Teste reproduzível do instalar-git-hooks.py: instala, bloqueia commit com segredo, respeita hook alheio e hooksPath, remove.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; IG="$ROOT/scripts/instalar-git-hooks.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mkrepo(){ rm -rf "$1"; mkdir -p "$1/.claude/hooks" "$1/scripts"; cp "$ROOT/.claude/hooks/scanner.py" "$1/.claude/hooks/"; cp "$ROOT/.claude/harness.config.json" "$1/.claude/"; cp "$ROOT/scripts/gate.py" "$1/scripts/"
  ( cd "$1" && git init -q && git config user.email t@t && git config user.name t && git config core.autocrlf false ); }
R="$W/r"; mkrepo "$R"
$PY "$IG" --repo "$R" >/dev/null 2>&1; c=$?
[ $c -eq 0 ] && [ -f "$R/.git/hooks/pre-commit" ] && [ -f "$R/.git/hooks/pre-push" ] && ok "instala pre-commit e pre-push" || fail "instalação falhou (exit $c)"
grep -q "gerado por scripts/instalar-git-hooks.py" "$R/.git/hooks/pre-commit" && head -1 "$R/.git/hooks/pre-commit" | grep -q '^#!/bin/sh' && ok "script sh com a marca do harness" || fail "marca ou shebang ausentes"
[ -x "$R/.git/hooks/pre-commit" ] && ok "hook executável" || fail "hook sem permissão de execução"
grep -qF "$($PY -c 'import sys,os;print(os.path.dirname(sys.executable).replace(chr(92),"/"))' | tr -d '\r')" "$R/.git/hooks/pre-commit" && ok "usa o caminho absoluto do interpretador que instalou" || fail "interpretador não é absoluto"
! grep -q $'\r' "$R/.git/hooks/pre-commit" && ok "hook sem CRLF (o sh do git exige LF)" || fail "hook com CRLF"
( cd "$R" && echo "x = 1" > a.py && git add a.py && git commit -q -m "ok" ) >/dev/null 2>&1; [ $? -eq 0 ] && ok "commit limpo passa pelo hook" || fail "commit limpo foi bloqueado"
CHAVE="AKIA""QWERTY123456ABCD"
( cd "$R" && printf 'key = "%s"\n' "$CHAVE" > b.py && git add b.py && git commit -q -m "com segredo" ) >/dev/null 2>&1; c=$?
[ $c -ne 0 ] && [ -z "$(cd "$R" && git log --oneline | grep 'com segredo')" ] && ok "commit com segredo é bloqueado pelo hook" || fail "commit com segredo passou (exit $c)"
# hook alheio é preservado
R2="$W/r2"; mkrepo "$R2"; printf '#!/bin/sh\necho meu-hook\n' > "$R2/.git/hooks/pre-commit"
out=$($PY "$IG" --repo "$R2" 2>&1); echo "$out" | grep -q "AVISO" && grep -q "meu-hook" "$R2/.git/hooks/pre-commit" && ok "pre-commit de terceiros é mantido, com aviso" || fail "hook alheio foi sobrescrito"
# core.hooksPath
R3="$W/r3"; mkrepo "$R3"; ( cd "$R3" && git config core.hooksPath .githooks ); $PY "$IG" --repo "$R3" >/dev/null 2>&1
[ -f "$R3/.githooks/pre-commit" ] && [ ! -f "$R3/.git/hooks/pre-commit" ] && ok "respeita core.hooksPath" || fail "ignorou core.hooksPath"
# idempotente e remover
$PY "$IG" --repo "$R" >/dev/null 2>&1; [ $? -eq 0 ] && ok "reinstalar sobre o próprio hook é permitido" || fail "reinstalação falhou"
$PY "$IG" --repo "$R" --remover >/dev/null 2>&1; [ ! -f "$R/.git/hooks/pre-commit" ] && ok "--remover tira os hooks do harness" || fail "--remover não removeu"
$PY "$IG" --repo "$R2" --remover >/dev/null 2>&1; grep -q "meu-hook" "$R2/.git/hooks/pre-commit" && ok "--remover não toca em hook de terceiros" || fail "--remover apagou hook alheio"
out=$($PY "$IG" --repo "$W/nao-e-repo" 2>&1); [ $? -eq 2 ] && ok "fora de um repositório git: exit 2" || fail "pasta sem git aceita"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
