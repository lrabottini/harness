#!/usr/bin/env bash
# Teste reproduzível do instalar-git-hooks.py: instala, bloqueia commit com segredo, respeita hook alheio e hooksPath, remove.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; IG="$ROOT/scripts/instalar-git-hooks.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mkrepo(){ rm -rf "$1"; mkdir -p "$1/.claude/hooks" "$1/scripts"; cp "$ROOT/.claude/hooks/scanner.py" "$1/.claude/hooks/"; cp "$ROOT/.claude/harness.config.json" "$1/.claude/"; cp "$ROOT/scripts/gate.py" "$1/scripts/"; cp "$ROOT/scripts/git_branch_check.py" "$1/scripts/" 2>/dev/null
  ( cd "$1" && git init -q && git config user.email t@t && git config user.name t && git config core.autocrlf false && git checkout -q -b feat/teste ); }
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
# branch protegido: o commit direto no branch protegido é barrado pelo hook, mesmo sem o agente
RB="$W/rb"; mkrepo "$RB"; $PY "$IG" --repo "$RB" >/dev/null 2>&1
( cd "$RB" && git commit -q --allow-empty -m "base" ) >/dev/null 2>&1   # dá existência ao feat/teste: o commit-base num branch de feature passa
( cd "$RB" && git checkout -q -b main && git commit -q --allow-empty -m "direto" ) >/dev/null 2>&1; c=$?
[ $c -ne 0 ] && [ -z "$(cd "$RB" && git log --oneline 2>/dev/null | grep direto)" ] && ok "pre-commit bloqueia commit direto no branch protegido (main, da lista)" || fail "commit direto em main passou (exit $c)"
( cd "$RB" && git checkout -q feat/teste && git commit -q --allow-empty -m "feature" ) >/dev/null 2>&1; [ $? -eq 0 ] && ok "pre-commit libera commit em branch de feature" || fail "commit em feature foi bloqueado"
out=$(cd "$RB" && git checkout -q main && git commit --allow-empty -m "direto2" 2>&1); echo "$out" | grep -qi "branch protegido" && ok "a mensagem do bloqueio diz que o branch é protegido" || fail "mensagem do bloqueio sem a explicação"
# pre-push: origem bare com o branch principal trunk (fora da lista), clone com origin/HEAD apontando para ele
BARE="$W/origem.git"; SEED="$W/semente"; CL="$W/clone"
git init -q --bare "$BARE" && git -C "$BARE" symbolic-ref HEAD refs/heads/trunk
git init -q "$SEED" && git -C "$SEED" checkout -q -b trunk && git -C "$SEED" -c user.name=t -c user.email=t@t commit -q --allow-empty -m inicial \
  && git -C "$SEED" remote add origin "$BARE" && git -C "$SEED" push -q origin trunk 2>/dev/null
git clone -q "$BARE" "$CL" 2>/dev/null; mkdir -p "$CL/.claude/hooks" "$CL/scripts"
cp "$ROOT/.claude/hooks/scanner.py" "$CL/.claude/hooks/"; cp "$ROOT/scripts/gate.py" "$CL/scripts/"; cp "$ROOT/scripts/git_branch_check.py" "$CL/scripts/" 2>/dev/null
$PY - "$ROOT/.claude/harness.config.json" "$CL/.claude/harness.config.json" <<'P'
import json, sys
c = json.load(open(sys.argv[1], encoding="utf-8")); c["commands"] = {k: "{python} -c pass" for k in c["commands"]}
json.dump(c, open(sys.argv[2], "w", encoding="utf-8"))
P
( cd "$CL" && git config user.email t@t && git config user.name t && git config core.autocrlf false && git checkout -q -b feat/y && git commit -q --allow-empty -m "trabalho" ) >/dev/null 2>&1
$PY "$IG" --repo "$CL" >/dev/null 2>&1
( cd "$CL" && git push -q origin feat/y ) >/dev/null 2>&1; [ $? -eq 0 ] && ok "pre-push libera o push de um branch de feature" || fail "push de feature foi bloqueado"
( cd "$CL" && git push -q origin HEAD:trunk ) >/dev/null 2>&1; c=$?
[ $c -ne 0 ] && [ -z "$(git -C "$BARE" log --oneline trunk 2>/dev/null | grep trabalho)" ] && ok "pre-push bloqueia o push para o branch principal detectado (trunk, fora da lista)" || fail "push para trunk passou (exit $c)"
( cd "$CL" && git push -q origin HEAD:main ) >/dev/null 2>&1; [ $? -ne 0 ] && ok "pre-push bloqueia o push para main, da lista" || fail "push para main passou"
( cd "$CL" && git push -q origin --delete trunk ) >/dev/null 2>&1; c=$?
[ $c -ne 0 ] && git -C "$BARE" rev-parse -q --verify refs/heads/trunk >/dev/null && ok "pre-push bloqueia a remoção do branch principal" || fail "remoção de trunk passou (exit $c)"
( cd "$CL" && git push -q origin --all ) >/dev/null 2>&1; [ -n "$(git -C "$BARE" log --oneline trunk | grep trabalho)" ] && fail "push --all levou o trabalho para o principal" || ok "push --all não leva commits para o branch principal"
# o instalador entrega os dois scripts aos projetos
IX="$ROOT/scripts/instalar-harness.py"; DEST="$W/dest"; mkdir -p "$DEST"; $PY "$IX" --destino "$DEST" --sem-hooks >/dev/null 2>&1
[ -f "$DEST/scripts/git_branch_check.py" ] && [ -f "$DEST/scripts/instalar-git-hooks.py" ] && ok "instalar-harness copia git_branch_check.py e instalar-git-hooks.py" || fail "instalar-harness não copiou os scripts dos hooks do git"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
