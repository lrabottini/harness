#!/usr/bin/env bash
# Teste reproduzível do review_check.py: a revisão completa passa; a incompleta reprova; cada quebra plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/review_check.py"
EX="$SKILL/examples/feature-exemplo"
INC="$SKILL/examples/incompleto"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
P="$W/p"; S="$P/docs/specs/TKT-1-demo"; R="$S/evidence/revisao/REVISAO-001.md"
mk(){ rm -rf "$P"; cp -r "$EX" "$P"; cp "$EX/mudanca-completa.patch" "$W/d.patch"; }
run(){ python3 "$CHECK" --feature-dir "$S" --diff-file "$W/d.patch" --autor "Dev A" --revisor "Tech lead B" --revisao "${REV:-$R}" --root "$P" --today 2026-12-05 --all 2>&1; }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "revisão completa passa (exit 0)" || { fail "revisão completa reprovada"; echo "$out" | head -5; }
out=$(python3 "$CHECK" --feature-dir "$INC/docs/specs/TKT-1-demo" --diff-file "$INC/mudanca-incompleta.patch" --autor "Dev A" --revisor "Dev A" --revisao "$INC/docs/specs/TKT-1-demo/evidence/revisao/REVISAO-002.md" --root "$INC" --today 2026-12-05 --all 2>&1); c=$?
[ $c -eq 1 ] && ok "revisão incompleta reprovada (exit 1)" || fail "incompleta aprovada"

check(){ # descrição, comando de mutação (em $P e $W), texto esperado
  mk; ( cd "$P" && eval "$2" ) 2>/dev/null; out=$(run)
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
out=$(python3 "$CHECK" --feature-dir "$S" --diff-file "$W/d.patch" --autor "Tech lead B" --revisor "Tech lead B" --revisao "$R" --root "$P" --today 2026-12-05 --all 2>&1); echo "$out" | grep -qF "mesma pessoa" && ok "independência -> detectado" || fail "independência não detectada"
check "veredito contradiz achados abertos" "sed -i 's/APROVADO COM RESSALVAS/APROVADO/' $R" "os achados abertos pedem"
check "sem seção não revisado" "sed -i '/## Não revisado/,\$d' $R" "não diz o que não foi revisado"
check "sem evidência de execução" "rm -f $S/evidence/execucao.md" "não tem evidência de execução"
check "bloqueador sem proposta de correção" "printf -- '- [alto] src/pedidos/cancelamento.py:2 — defeito REV-009 origem: feature-development\n' >> $R" "sem proposta de correção"
check "escape sem falha de retroalimentação" "rm -f $P/docs/retro/falhas/FAL-001.md" "tinha origem em test-implementation"
check "cadência de revisão acima do limite" "sed -i 's/^- tempo_min: 45/- tempo_min: 5/' $R" "por minuto"
check "teste desativado no diff" "printf 'diff --git a/tests/x.test.js b/tests/x.test.js\n--- a/tests/x.test.js\n+++ b/tests/x.test.js\n@@ -0,0 +1 @@\n+xit(\"x\", () => {});\n' >> $W/d.patch" "teste desativado no diff"
check "limite de cobertura reduzido" "printf 'diff --git a/.claude/harness.config.json b/.claude/harness.config.json\n--- a/.claude/harness.config.json\n+++ b/.claude/harness.config.json\n@@ -1 +1 @@\n-  \"coverage_min\": 80,\n+  \"coverage_min\": 60,\n' >> $W/d.patch" "limite reduzido"
check "método async void em produção" "printf 'diff --git a/src/pedidos/h.cs b/src/pedidos/h.cs\n--- a/src/pedidos/h.cs\n+++ b/src/pedidos/h.cs\n@@ -0,0 +1 @@\n+public async void Handle() { }\n' >> $W/d.patch" "método async void"
check "supressão de aviso sem justificativa" "printf 'diff --git a/src/pedidos/s.ts b/src/pedidos/s.ts\n--- a/src/pedidos/s.ts\n+++ b/src/pedidos/s.ts\n@@ -0,0 +1 @@\n+// eslint-disable-next-line\n' >> $W/d.patch" "supressão de aviso"
check "espera fixa em produção" "printf 'diff --git a/src/pedidos/w.cs b/src/pedidos/w.cs\n--- a/src/pedidos/w.cs\n+++ b/src/pedidos/w.cs\n@@ -0,0 +1 @@\n+Thread.Sleep(200);\n' >> $W/d.patch" "espera fixa"
check "SQL concatenado" "printf 'diff --git a/src/pedidos/q.cs b/src/pedidos/q.cs\n--- a/src/pedidos/q.cs\n+++ b/src/pedidos/q.cs\n@@ -0,0 +1 @@\n+var s = \"SELECT * FROM pedido WHERE id = \x27\" + id;\n' >> $W/d.patch" "possível SQL montado por concatenação"
check "rótulo de achado inválido" "printf -- '- [importante] src/pedidos/x.cs:1 — algo\n' >> $R" "sem rótulo válido"
out=$(REV="$W/nao-existe.md" run); echo "$out" | grep -qF "O relatório de revisão não existe" && ok "relatório ausente -> detectado" || fail "relatório ausente não detectado"
check "número mágico em condição" "printf 'diff --git a/src/pedidos/m.cs b/src/pedidos/m.cs\n--- a/src/pedidos/m.cs\n+++ b/src/pedidos/m.cs\n@@ -0,0 +1 @@\n+if (dias > 365) { }\n' >> $W/d.patch" "número mágico 365"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
