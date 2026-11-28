#!/usr/bin/env bash
# Teste reproduzível do flow_check.py: o fluxo completo passa; o incompleto reprova; cada quebra plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/flow_check.py"
EX="$SKILL/examples/feature-exemplo"
INC="$SKILL/examples/incompleto"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/root"; F="$R/docs/specs/TKT-1-demo"
mk(){ rm -rf "$R"; mkdir -p "$R"; cp -r "$EX/." "$R/"; }
run(){ ( cd "$R" && python3 "$CHECK" --feature-dir docs/specs/TKT-1-demo --root . --today 2026-12-05 --all 2>&1 ); }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "fluxo completo passa (exit 0)" || { fail "fluxo completo reprovado"; echo "$out" | head -4; }
out=$(python3 "$CHECK" --feature-dir "$INC/docs/specs/TKT-1-demo" --root "$INC" --today 2026-12-05 --all 2>&1); c=$?
[ $c -eq 1 ] && ok "fluxo incompleto reprovado (exit 1)" || fail "incompleto aprovado"

check(){ mk; ( cd "$R" && eval "$2" ) 2>/dev/null; out=$(run); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "portão humano aprovado por agente" "sed -i 's/| G2 | aprovado | Arquiteto |/| G2 | aprovado | agente |/' docs/specs/TKT-1-demo/STATUS.md" "o aprovador é ‘agente’"
check "evidência de portão ausente" "rm -f docs/specs/TKT-1-demo/evidence/gap-check.md" "sem a evidência evidence/gap-check.md"
check "aprovação contra evidência negativa" "sed -i 's/veredito: OK/veredito: NÃO APROVADO/' docs/specs/TKT-1-demo/evidence/spec-check.md" "diz ‘NÃO APROVADO’"
check "portão pulado" "sed -i 's/| Arquitetura | G2 | aprovado |/| Arquitetura | G2 | pendente |/' docs/specs/TKT-1-demo/STATUS.md" "G3 está aprovado, mas G2 não está"
check "artefato de fase posterior sem portão" "sed -i 's/| Especificação | G1 | aprovado | Gerente de Operações | 2026-11-22 |/| Especificação | G1 | pendente | | |/' docs/specs/TKT-1-demo/STATUS.md" "03-architecture.md existe, mas o portão G1 ainda não está aprovado"
check "retorno sem motivo" "printf -- '- 2026-11-27 | retorno | G3 | voltou | para: especificacao\n' >> docs/specs/TKT-1-demo/decisoes.md" "Retorno de fase sem motivo"
check "divergência aberta" "printf -- '- 2026-11-28 | divergencia | G2 | conflito PO x arquitetura | PO | status: aberta | escalado a: Diretor\n' >> docs/specs/TKT-1-demo/decisoes.md" "Divergência entre papéis ainda aberta"
check "risco aceito vencido" "sed -i 's/prazo: 2026-12-31/prazo: 2026-11-01/' docs/specs/TKT-1-demo/riscos.md" "venceu em 2026-11-01"
check "risco aceito sem dono" "sed -i 's/dono: Arquiteto | //' docs/specs/TKT-1-demo/riscos.md" "risco aceito sem dono"
check "mudança aberta depois da implementação" "mkdir -p docs/specs/TKT-1-demo/changes; printf '# CR-001\nStatus: aberto\n' > docs/specs/TKT-1-demo/changes/CR-001.md" "CR-001.md está aberto"
check "WIP acima do limite" "printf '{\"limites\": {\"revisao\": 5}, \"atual\": {\"revisao\": 9}}\n' > docs/flow/wip.json" "acima do limite"
check "entrega aprovada sem fechamento" "sed -i 's/| Entrega | G7 | pendente | | |/| Entrega | G7 | aprovado | Gerente | 2026-12-05 |/' docs/specs/TKT-1-demo/STATUS.md" "sem o checklist de fechamento"
check "item de fechamento não marcado" "sed -i 's/| Entrega | G7 | pendente | | |/| Entrega | G7 | aprovado | Gerente | 2026-12-05 |/' docs/specs/TKT-1-demo/STATUS.md; printf '# Fechamento\n- [x] retroalimentação registrada (FAL e ACAO das falhas)\n' > docs/specs/TKT-1-demo/evidence/fechamento.md; printf '# pr\n' > docs/specs/TKT-1-demo/evidence/pr.md" "Item de fechamento não marcado"
check "aprovação sem registro de decisão" "sed -i '/| aprovacao | G1 |/d' docs/specs/TKT-1-demo/decisoes.md" "não tem entrada de aprovação"
mk; rm -f "$F/STATUS.md"; out=$(run); echo "$out" | grep -qF "Não há STATUS.md" && ok "sem STATUS -> detectado" || fail "sem STATUS não detectado"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
