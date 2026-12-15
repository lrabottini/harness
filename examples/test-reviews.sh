#!/usr/bin/env bash
# Teste reproduzível do review_status.py: cobertura, registro, desatualização e neutralidade de fim de linha.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; RS="$ROOT/scripts/review_status.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/r"; mkdir -p "$R/.claude/skills/security-testing/references" "$R/docs/reviews"
cp "$ROOT/.claude/skills/security-testing/SKILL.md" "$R/.claude/skills/security-testing/"; cp "$ROOT/.claude/skills/security-testing/references/ferramentas.md" "$ROOT/.claude/skills/security-testing/references/cadeia-de-ataque.md" "$R/.claude/skills/security-testing/references/"
cat > "$R/docs/reviews/escopos.json" <<'EOF'
{"versao":1,"papeis":{"AppSec":"x","DPO/Jurídico":"y"},"skills":{"security-testing":["AppSec"]},"arquivos":{}}
EOF
echo '{"revisoes":[]}' > "$R/docs/reviews/registro.json"
F=".claude/skills/security-testing/references/ferramentas.md"
rs(){ $PY "$RS" --root "$R" "$@" 2>&1; }
out=$(rs); echo "$out" | grep -q "0 de 3 pares" && ok "sem revisões: 0 de 3 (0%)" || { fail "contagem inicial incorreta"; echo "$out" | head -3; }
out=$(rs --escopo "$F"); [ "$out" = "AppSec" ] && ok "--escopo informa o papel exigido" || fail "--escopo incorreto: $out"
out=$(rs --registrar "$F" --papel AppSec --revisor revisor-01 --observacao "ok" --data 2026-12-02); [ $? -eq 0 ] && ok "registra a revisão" || fail "registro falhou: $out"
out=$(rs); echo "$out" | grep -q "1 de 3 pares" && ok "cobertura sobe para 1 de 3" || { fail "cobertura incorreta"; echo "$out" | head -3; }
echo "linha nova" >> "$R/$F"; out=$(rs --detalhe); echo "$out" | grep -q "DESATUALIZADO" && echo "$out" | grep -q "0 de 3 pares" && ok "arquivo alterado depois da revisão fica DESATUALIZADO" || { fail "desatualização não detectada"; echo "$out" | head -8; }
rs --registrar "$F" --papel AppSec --revisor revisor-02 --data 2026-12-03 >/dev/null; out=$(rs); echo "$out" | grep -q "1 de 3 pares" && ok "nova revisão do arquivo alterado volta a contar" || fail "nova revisão não contou"
# CRLF não desatualiza (o hash ignora o fim de linha)
$PY - "$R/$F" <<'PY'
import sys; p = sys.argv[1]; b = open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"); open(p, "wb").write(b)
PY
out=$(rs); echo "$out" | grep -q "1 de 3 pares" && ok "converter para CRLF não desatualiza a revisão (neutro de SO)" || { fail "CRLF desatualizou a revisão"; echo "$out" | head -3; }
out=$(rs --registrar "$F" --papel "DPO/Jurídico" --revisor x); [ $? -eq 2 ] && echo "$out" | grep -q "não exige revisão" && ok "papel que não é exigido para o arquivo é recusado" || fail "papel indevido aceito"
out=$(rs --registrar "$F" --papel Inexistente --revisor x); [ $? -eq 2 ] && ok "papel inexistente é recusado" || fail "papel inexistente aceito"
out=$(rs --registrar "arquivo-que-nao-existe.md" --papel AppSec --revisor x); [ $? -eq 2 ] && ok "arquivo inexistente é recusado" || fail "arquivo inexistente aceito"
out=$(rs --registrar "$F" --papel AppSec); [ $? -eq 2 ] && ok "--registrar sem --revisor é recusado" || fail "registro sem revisor aceito"
rs --minimo 90 >/dev/null; [ $? -eq 1 ] && ok "--minimo 90 com 33%: exit 1" || fail "--minimo não reprovou"
rs --minimo 20 >/dev/null; [ $? -eq 0 ] && ok "--minimo 20 com 33%: exit 0" || fail "--minimo reprovou indevidamente"
n=$($PY -c "import json,sys;print(len(json.load(open(sys.argv[1],encoding='utf-8'))['revisoes']))" "$R/docs/reviews/registro.json"); [ "$n" = "2" ] && ok "o registro preserva o histórico das revisões (2)" || fail "histórico do registro incorreto ($n)"
echo '{ quebrado' > "$R/docs/reviews/registro.json"; out=$(rs); [ $? -eq 2 ] && ok "registro com JSON inválido: exit 2" || fail "JSON inválido aceito"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
