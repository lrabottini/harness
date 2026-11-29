#!/usr/bin/env bash
# Teste reproduzível da retroalimentação: o exemplo completo passa; cada quebra plantada é detectada.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$ROOT/scripts/retro_check.py"
EX="$ROOT/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mk(){ rm -rf "$W/r"; cp -r "$EX/retro-exemplo" "$W/r"; }
run(){ python3 "$CHECK" --root "$W/r" --today 2026-12-05 --all "$@" 2>&1; }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "retroalimentação completa passa (exit 0)" || { fail "completa reprovada"; echo "$out" | head -5; }
mk; out=$(run --feature TKT-1-demo); c=$?
[ $c -eq 0 ] && ok "feature com falha alta tratada passa o gate" || { fail "gate de feature reprovou indevidamente"; echo "$out" | head -5; }

check(){ # descrição, comando de mutação (em $W/r), texto esperado, argumentos extras
  mk; ( cd "$W/r" && eval "$2" ) 2>/dev/null
  out=$(run ${4:-})
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
check "teste de regressão ausente" "rm -f tests/retro/FAL-001-caso.md" "teste de regressão não existe"
check "ação implementada sem histórico" "sed -i '/ACAO-001/d' .claude/skills/spec-writing/CHANGELOG.md" "não aparece no histórico"
check "escape sem ação" "sed -i 's/^- acao: ACAO-001/- acao: nenhuma/' docs/retro/falhas/FAL-001.md; rm -f docs/retro/acoes/ACAO-001.md" "escapou de spec-writing"
check "origem inválida" "sed -i 's/^- origem: spec-writing/- origem: spec/' docs/retro/falhas/FAL-001.md" "não é uma fase válida"
check "ação referenciada inexistente" "sed -i 's/^- acao: ACAO-001/- acao: ACAO-099/' docs/retro/falhas/FAL-001.md" "ACAO-099, que não existe"
check "dispensa sem justificativa" "sed -i '/^- justificativa:/d' docs/retro/falhas/FAL-002.md" "não tem justificativa"
check "falha alta aberta bloqueia a feature" "sed -i 's/^- status: tratada/- status: aberta/' docs/retro/falhas/FAL-001.md" "fica bloqueada" "--feature TKT-1-demo"
check "recorrência sem ação implementada" "for n in 010 011; do sed \"s/FAL-001/FAL-\$n/; s/^- origem: spec-writing/- origem: solution-architecture/; s/^- tipo: especificacao/- tipo: arquitetura/; s/^- acao: ACAO-001/- acao: nenhuma/; s/^- status: tratada/- status: tratada/\" docs/retro/falhas/FAL-001.md > docs/retro/falhas/FAL-\$n.md; printf -- '- justificativa: x\n' >> docs/retro/falhas/FAL-\$n.md; done" "falhas de arquitetura com origem em solution-architecture"
check "rejeição sem motivo" "printf -- '---\n' >/dev/null; printf '# ACAO-010\n- falhas: FAL-002\n- skill_alvo: spec-writing\n- tipo_mudanca: regra\n- descricao: x\n- arquivo_alvo: x\n- status: rejeitada\n- data_abertura: 2026-12-01\n' > docs/retro/acoes/ACAO-010.md" "rejeitada sem motivo"
check "skill alvo inexistente" "printf '# ACAO-011\n- falhas: FAL-002\n- skill_alvo: xyz\n- tipo_mudanca: regra\n- descricao: x\n- arquivo_alvo: x\n- status: aberta\n- data_abertura: 2026-12-01\n' > docs/retro/acoes/ACAO-011.md" "skill alvo ‘xyz’ não existe"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
