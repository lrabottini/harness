#!/usr/bin/env bash
# Teste reproduzível do gate.py: comando vazio continua reprovando em --all; "n/a: <justificativa>" dispensa o passo
# de forma visível, e some a dispensa quando falta a justificativa ou quando o passo é secrets ou unit.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; GATE="${GATE_PY:-$ROOT/scripts/gate.py}"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
unset HARNESS_GATE_CONFIG  # o teste define a própria configuração; a do ambiente (CI) não pode interferir
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/r"; mkdir -p "$R/scripts" "$R/.claude"; cp "$GATE" "$R/scripts/gate.py"
# cfg nome=valor ...: todos os passos com comando que passa; cada argumento substitui um passo
cfg(){ $PY - "$R/.claude/harness.config.json" "$@" <<'P'
import json, sys
passos = ["secrets", "lint", "typecheck", "build", "unit", "integration", "e2e", "sast", "deps_audit"]
cmds = {p: "{python} -c pass" for p in passos}
for a in sys.argv[2:]:
    k, v = a.split("=", 1); cmds[k] = v
json.dump({"commands": cmds}, open(sys.argv[1], "w", encoding="utf-8"))
P
}
run(){ out=$($PY "$R/scripts/gate.py" "$@" 2>&1); c=$?; }
expect(){ # descrição, exit esperado, trecho esperado na saída (vazio = não confere)
  if [ "$c" -eq "$2" ] && { [ -z "$3" ] || echo "$out" | grep -qF "$3"; }; then ok "$1"; else fail "$1 (exit $c, esperado $2; trecho: $3)"; echo "$out" | head -6; fi; }

cfg; run --all; expect "todos os passos com comando: exit 0" 0 ""
cfg "lint="; run --all; expect "comando vazio em --all continua reprovando" 1 "NÃO CONFIGURADO"
cfg "lint="; run --quick; expect "comando vazio em --quick continua sendo pulado" 0 "pulado (não configurado)"
cfg "build=n/a: repositório só tem scripts, não há o que compilar"; run --all
expect "n/a com justificativa: exit 0" 0 "N/A"
expect "n/a com justificativa aparece no resumo com o motivo" 0 "build: repositório só tem scripts"
cfg "build=N/A: repositório só tem scripts, não há o que compilar"; run --all; expect "N/A em maiúsculas vale" 0 "build: repositório"
cfg "build=n/a:"; run --all; expect "n/a sem justificativa reprova" 1 "N/A SEM JUSTIFICATIVA"
cfg "build=n/a"; run --all; expect "n/a sem dois-pontos reprova" 1 "N/A SEM JUSTIFICATIVA"
cfg "build=n/a: x"; run --all; expect "justificativa curta demais reprova" 1 "N/A SEM JUSTIFICATIVA"
cfg "unit=n/a: não há testes unitários neste projeto"; run --all; expect "unit não aceita n/a" 1 "N/A NÃO PERMITIDO"
cfg "secrets=n/a: não há segredos neste projeto, é só documentação"; run --all; expect "secrets não aceita n/a" 1 "N/A NÃO PERMITIDO"
cfg "unit=n/a: não há testes unitários neste projeto"; run --quick; expect "unit não aceita n/a também em --quick" 1 "N/A NÃO PERMITIDO"
cfg "build=n/a: repositório só tem scripts, não há o que compilar" "lint={python} -c \"import sys; sys.exit(3)\""; run --all
expect "n/a não esconde falha de outro passo" 1 "FALHOU (exit 3)"
cfg "build=n/a: repositório só tem scripts, não há o que compilar"; run --quick; expect "n/a em --quick: exit 0" 0 ""
# configuração própria: --config, HARNESS_GATE_CONFIG e a precedência (a opção ganha da variável)
cfg "lint=n/a: configuração padrão, não deve ser usada nos casos abaixo"
cp "$R/.claude/harness.config.json" "$R/padrao.json"
cfg "lint={python} -c \"import sys; sys.exit(4)\""; cp "$R/.claude/harness.config.json" "$R/falha-lint.json"; cp "$R/padrao.json" "$R/.claude/harness.config.json"
run --all --config falha-lint.json; expect "--config relativo à raiz do repositório" 1 "FALHOU (exit 4)"
run --all --config "$R/falha-lint.json"; expect "--config com caminho absoluto" 1 "FALHOU (exit 4)"
c=0; out=$(HARNESS_GATE_CONFIG=falha-lint.json $PY "$R/scripts/gate.py" --all 2>&1) || c=$?; expect "HARNESS_GATE_CONFIG usa o arquivo indicado" 1 "FALHOU (exit 4)"
c=0; out=$(HARNESS_GATE_CONFIG=falha-lint.json $PY "$R/scripts/gate.py" --all --config padrao.json 2>&1) || c=$?; expect "a opção --config ganha da variável" 0 "N/A"
c=0; out=$(HARNESS_GATE_CONFIG= $PY "$R/scripts/gate.py" --all 2>&1) || c=$?; expect "variável vazia vale como ausente (usa o padrão)" 0 "N/A"
run --all --config nao-existe.json; expect "--config com arquivo inexistente: exit 2" 2 "arquivo de configuração não encontrado"
run --all --config; expect "--config sem caminho: exit 2" 2 "exige o caminho"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
