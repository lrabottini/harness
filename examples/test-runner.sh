#!/usr/bin/env bash
# Teste reproduzível do run-all-tests.py: lista, filtra, usa shims, detecta falha e orienta quando falta bash.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; RT="$ROOT/scripts/run-all-tests.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
n=$($PY "$RT" --listar | wc -l); [ "$n" -ge 20 ] && ok "--listar encontra as baterias ($n)" || fail "--listar encontrou poucas ($n)"
$PY "$RT" --listar | grep -q "test-guard.sh" && $PY "$RT" --listar | grep -q "test-papercut.sh" && ok "--listar inclui as baterias das skills e as gerais" || fail "--listar incompleto"
out=$($PY "$RT" --filtro test-governanca --forcar-shim 2>&1); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "shim python3" && echo "$out" | grep -q "1 de 1 baterias" && ok "--filtro + --forcar-shim: roda 1 bateria usando o shim de python3" || { fail "filtro com shim falhou (exit $c)"; echo "$out" | head -5; }
out=$($PY "$RT" --filtro nada-disso 2>&1); [ $? -eq 2 ] && ok "filtro sem resultado: exit 2" || fail "filtro vazio aceito"
# falha detectada e relatada
M="$W/m"; mkdir -p "$M/scripts" "$M/examples" "$M/.claude/skills"; cp "$RT" "$M/scripts/"
printf '#!/usr/bin/env bash\necho "OK    caso a"\necho "FALHA caso b"\nexit 1\n' > "$M/examples/test-0-quebrada.sh"
printf '#!/usr/bin/env bash\necho "OK    caso a"\necho "Todos os casos passaram."\n' > "$M/examples/test-boa.sh"
out=$($PY "$M/scripts/run-all-tests.py" 2>&1); c=$?
[ $c -eq 1 ] && echo "$out" | grep -q "FALHA test-0-quebrada.sh" && echo "$out" | grep -q "OK    test-boa.sh" && echo "$out" | grep -q "FALHA caso b" && ok "bateria que falha: exit 1, relatada com a linha da falha" || { fail "falha não relatada (exit $c)"; echo "$out" | head -6; }
out=$($PY "$M/scripts/run-all-tests.py" --falha-rapida 2>&1); echo "$out" | grep -q "0 de 1 baterias" && ok "--falha-rapida interrompe na primeira falha (a boa nem roda)" || fail "--falha-rapida não interrompeu"
printf '#!/usr/bin/env bash\necho "Todos os casos passaram."\nexit 3\n' > "$M/examples/test-exit3.sh"; rm "$M/examples/test-0-quebrada.sh"
out=$($PY "$M/scripts/run-all-tests.py" 2>&1); [ $? -eq 1 ] && ok "mensagem de sucesso com código de saída diferente de zero conta como falha" || fail "código de saída ignorado"
echo "$out" | grep -q "sem linha FALHA; exit 3" && ok "bateria que falha sem linha FALHA mostra o exit e o fim da saída" || { fail "falha sem linha FALHA sem diagnóstico"; echo "$out" | head -4; }
# sem bash: orientação clara (só faz sentido onde o bash fica fora do PATH que definimos)
PYABS=$(command -v $PY); out=$(env PATH="$W/vazio" LOCALAPPDATA="$W/vazio" ProgramFiles="$W/vazio" "ProgramFiles(x86)=$W/vazio" $PYABS "$RT" --filtro test-governanca 2>&1); c=$?
[ $c -eq 2 ] && echo "$out" | grep -q "bash não encontrado" && ok "sem bash: exit 2 com orientação (Git for Windows)" || { fail "ausência de bash mal tratada (exit $c)"; echo "$out" | head -3; }
out=$($PY "$RT" --filtro test-governanca --json 2>&1); echo "$out" | $PY -c "import json,sys;d=json.load(sys.stdin);assert d['baterias'][0]['ok'] and d['baterias'][0]['casos']>5" 2>/dev/null && ok "--json emite resultado estruturado" || fail "--json inválido"
# as baterias são herméticas: variável de configuração do gate do CI não pode vazar para dentro delas
M2="$W/m2"; mkdir -p "$M2/scripts" "$M2/examples" "$M2/.claude/skills"; cp "$RT" "$M2/scripts/"
printf '#!/usr/bin/env bash\n[ -z "${HARNESS_GATE_CONFIG:-}" ] && { echo "OK    sem variavel"; echo "Todos os casos passaram."; } || { echo "FALHA variavel herdada"; exit 1; }\n' > "$M2/examples/test-higiene.sh"
out=$(HARNESS_GATE_CONFIG=.github/harness-gates.config.json $PY "$M2/scripts/run-all-tests.py" 2>&1); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "OK    test-higiene.sh" && ok "HARNESS_GATE_CONFIG não vaza para as baterias" || { fail "HARNESS_GATE_CONFIG vazou para a bateria (exit $c)"; echo "$out" | head -4; }
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
