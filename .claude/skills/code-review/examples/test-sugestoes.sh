#!/usr/bin/env bash
# Teste reproduzível das sugestões de correção: a revisão exige mudança concreta e teste para cada bloqueador/alto;
# a implementação (dev_check --sugestoes) só aceita sugestão implementada com commit ou recusada com motivo.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
RC="$SKILL/scripts/review_check.py"
DC="$SKILL/../feature-development/scripts/dev_check.py"
EX="$SKILL/examples/feature-exemplo"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
P="$W/p"; S="$P/docs/specs/TKT-1-demo"; R="$S/evidence/revisao/REVISAO-001.md"; SG="$S/evidence/revisao/sugestoes-REVISAO-001.md"
mk(){ rm -rf "$P"; cp -r "$EX" "$P"; cp "$EX/mudanca-completa.patch" "$W/d.patch"; printf -- '- [alto] src/pedidos/cancelamento.py:2 — defeito de validação REV-009 origem: feature-development\n' >> "$R"; }
rev(){ python3 "$RC" --feature-dir "$S" --diff-file "$W/d.patch" --autor "Dev A" --revisor "Tech lead B" --revisao "$R" --root "$P" --today 2026-12-05 --all 2>&1; }

mk; out=$(rev)
echo "$out" | grep -qF "não tem sugestão de correção" || echo "$out" | grep -qF "sem arquivo de sugestões" && ok "alto aberto sem sugestão é bloqueado" || fail "alto sem sugestão não bloqueado"

mk; printf -- '- SUG-001 | rotulo: alto | local: src/pedidos/cancelamento.py:2 | mudança: a definir | testes: teste de borda | status: pendente\n' > "$SG"; out=$(rev)
echo "$out" | grep -qF "não descreve a mudança concreta" && ok "mudança vaga ('a definir') é bloqueada" || fail "mudança vaga não bloqueada"

mk; printf -- '- SUG-001 | rotulo: alto | local: src/pedidos/cancelamento.py:2 | mudança: rejeitar valor negativo com erro tipado | testes: | status: pendente | REV-009\n' > "$SG"; out=$(rev)
echo "$out" | grep -qF "não diz qual teste prova a correção" && ok "sugestão sem teste associado é importante" || fail "sugestão sem teste não sinalizada"

mk; printf -- '- SUG-001 | rotulo: alto | local: src/pedidos/cancelamento.py:2 | mudança: rejeitar valor negativo com erro tipado | testes: teste de borda com valor negativo | status: pendente | REV-009\n' > "$SG"; out=$(rev)
echo "$out" | grep -qF "não tem sugestão de correção" && fail "sugestão concreta com REV ainda reprovada" || ok "sugestão concreta cobre o achado alto"

# implementação: dev_check --sugestoes
cp "$EX/mudanca-completa.patch" "$W/d.patch"
FD="$P/docs/specs/TKT-1-demo"
dev(){ python3 "$DC" --feature-dir "$FD" --repo "$P" --diff-file "$W/d.patch" --branch feat/TKT-1-cancelamento --commits-file "$W/c.txt" --sugestoes "$1" --all 2>&1; }
printf 'feat(pedido): cancela pedido pago (RF-001, CEN-001)\n' > "$W/c.txt"
mk_sug(){ printf -- "- SUG-001 | rotulo: $1 | local: src/pedidos/cancelamento.py:2 | mudança: ajustar | testes: caso de borda | status: $2 | $3\n" > "$W/sug.md"; }

mk_sug alto pendente ""; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "ainda está pendente" && ok "alto pendente bloqueia o merge" || fail "alto pendente não bloqueou"
mk_sug médio pendente ""; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "ainda está pendente" && echo "$out" | grep -q "\[importante\] SUG-001" && ok "médio pendente é importante, não bloqueia" || fail "médio pendente com severidade errada"
mk_sug alto implementada ""; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "marcada como implementada, mas sem commit" && ok "implementada sem commit bloqueia" || fail "implementada sem commit não bloqueou"
mk_sug alto implementada "commit: 3f9a1c2"; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "SUG-001" && fail "implementada com commit gerou alarme indevido" || ok "implementada com commit não gera alarme"
mk_sug alto recusada ""; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "recusada sem motivo" && ok "recusada sem motivo bloqueia" || fail "recusada sem motivo não bloqueou"
mk_sug alto recusada "motivo: risco aceito pelo dono até 2026-12-31"; out=$(dev "$W/sug.md")
echo "$out" | grep -qF "recusada sem motivo" && fail "recusada com motivo gerou alarme indevido" || ok "recusada com motivo não gera alarme"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
