#!/usr/bin/env bash
# Teste reproduzível da notação Big O na revisão: estimativa estática contra o declarado e validação empírica.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/review_check.py"
EX="$SKILL/examples/feature-exemplo"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
P="$W/p"; S="$P/docs/specs/TKT-1-demo"; R="$S/evidence/revisao/REVISAO-001.md"
mk(){ rm -rf "$P"; cp -r "$EX" "$P"; cp "$EX/mudanca-completa.patch" "$W/d.patch"; }
run(){ python3 "$CHECK" --feature-dir "$S" --diff-file "$W/d.patch" --autor "Dev A" --revisor "Tech lead B" --revisao "$R" --root "$P" --today 2026-12-05 --all 2>&1; }
NESTED='diff --git a/src/pedidos/cancelamento.py b/src/pedidos/cancelamento.py
--- a/src/pedidos/cancelamento.py
+++ b/src/pedidos/cancelamento.py
@@ -1,2 +1,9 @@
 public void cancelar_lista(List<Pedido> pedidos, List<int> ids) {
+    foreach (var p in pedidos) {
+        foreach (var i in ids) {
+            if (ids.Contains(p.Id)) { ok(); }
+        }
+    }
 }
'
check(){ mk; ( cd "$P" && eval "$2" ) 2>/dev/null; out=$(run); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
absent(){ mk; ( cd "$P" && eval "$2" ) 2>/dev/null; out=$(run); if echo "$out" | grep -qF "$3"; then fail "$1 -> alarme indevido ($3)"; else ok "$1 -> sem alarme"; fi; }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "caso completo com medição empírica consistente passa (exit 0)" || { fail "caso completo reprovou"; echo "$out" | head -4; }

check "custo O(n³) acima do declarado O(n) em caminho quente" "printf '%s' \"\$NESTED\" >> \"\$W/d.patch\"" "complexidade estimada O(n³), acima da declarada O(n)"
mk; printf '%s' "$NESTED" >> "$W/d.patch"; sed -i 's/| cancelar_lista | src\/pedidos\/cancelamento.py | O(n) | sim |/| cancelar_lista | src\/pedidos\/cancelamento.py | O(n) | não |/' "$S/evidence/complexidade.md"; out=$(run)
echo "$out" | grep -qF "acima da declarada O(n)" && echo "$out" | grep -q "\[importante\] cancelar_lista" && ok "mesmo custo fora de caminho quente vira importante" || fail "caminho não quente não virou importante"

mk; printf 'diff --git a/src/pedidos/f.py b/src/pedidos/f.py\n--- a/src/pedidos/f.py\n+++ b/src/pedidos/f.py\n@@ -1,1 +1,3 @@\n def fib(n):\n+    if n < 2: return n\n+    return fib(n-1) + fib(n-2)\n' >> "$W/d.patch"; out=$(run)
echo "$out" | grep -qF "fib tem complexidade estimada O(2^n)" || echo "$out" | grep -qF "sem complexidade declarada" && ok "recursão com duas chamadas detectada e sem declaração sinalizada" || fail "recursão exponencial não detectada"

check "validação empírica contradiz a declaração" "sed -i 's#empirica: evidence/complexidade/linear.csv#empirica: evidence/complexidade/quadratico.csv#; s/| cancelar_lista | src\/pedidos\/cancelamento.py | O(n) | sim |/| cancelar_lista | src\/pedidos\/cancelamento.py | O(n) | sim |/' docs/specs/TKT-1-demo/evidence/complexidade.md" "tempo cresce como O(n²), acima de O(n)"
check "medição declarada e ausente" "sed -i 's#linear.csv#nao-existe.csv#' docs/specs/TKT-1-demo/evidence/complexidade.md" "não existe"
check "medição inconclusiva (faixa de n estreita)" "printf 'n,tempo_ms\n1000,2\n1100,2.2\n1200,2.4\n1300,2.6\n' > docs/specs/TKT-1-demo/evidence/complexidade/curto.csv; sed -i 's#linear.csv#curto.csv#' docs/specs/TKT-1-demo/evidence/complexidade.md" "não é conclusiva"
check "complexidade declarada ilegível" "sed -i 's/| cancelar_lista | src\/pedidos\/cancelamento.py | O(n) |/| cancelar_lista | src\/pedidos\/cancelamento.py | O(lixo) |/' docs/specs/TKT-1-demo/evidence/complexidade.md" "não é reconhecida"
absent "busca binária (log n) dentro do declarado O(n)" "true" "acima da declarada"
mk; printf 'diff --git a/src/pedidos/busca.py b/src/pedidos/busca.py\n--- a/src/pedidos/busca.py\n+++ b/src/pedidos/busca.py\n@@ -1,1 +1,5 @@\n def cancelar_lista(vet, alvo):\n+    lo, hi = 0, len(vet)\n+    while lo < hi:\n+        mid = (lo + hi) // 2\n+        lo = mid + 1\n' >> "$W/d.patch"; out=$(run)
echo "$out" | grep -qF "acima da declarada" && fail "busca binária gerou alarme indevido" || ok "busca binária dentro do declarado não gera alarme"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
