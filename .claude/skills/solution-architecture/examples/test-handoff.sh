#!/usr/bin/env bash
# Teste reproduzível do check_handoff.py: monta uma feature de exemplo em diretório temporário,
# confirma que o handoff passa e que cada quebra controlada é detectada pela verificação esperada.
set -u
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL_DIR/scripts/check_handoff.py"
SPEC_EXAMPLE="$SKILL_DIR/../spec-writing/examples/02-spec.complete.md"
STACK_EXAMPLE="$SKILL_DIR/examples/03-stack-context.exemplo.md"
PERF_EXAMPLE="$SKILL_DIR/examples/PERF-001.exemplo.md"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
build() {
  rm -rf "$W/root"; mkdir -p "$W/root/docs/specs/feat2/evidence/perf" "$W/root/docs/adr" "$W/root/tests/architecture"
  F="$W/root/docs/specs/feat2"
  cp "$SPEC_EXAMPLE" "$F/02-spec.md"
  printf '### RNF-001 · Latência\n- tipo: RNF\n### RNF-002 · Entrega\n- tipo: RNF\n' > "$F/01-requirements.md"
  cp "$STACK_EXAMPLE" "$F/03-stack-context.md"
  cp "$PERF_EXAMPLE" "$F/evidence/perf/PERF-001.md"
  for n in 001 002 003; do printf '# ADR-%s\n**Status:** aceito\n**Data:** 2026-11-20 · **Revisão:** 2027-06-01\n**Reversibilidade:** mão dupla\n' "$n" > "$W/root/docs/adr/ADR-$n.md"; done
  echo "// FF-001" > "$W/root/tests/architecture/FF-001_banco_por_servico.test.ts"
  cp "$SKILL_DIR/examples/03-architecture.exemplo.md" "$F/03-architecture.md"
}
expect() { # descrição, código esperado, padrão esperado, mutação
  build; eval "$4"
  out=$(python3 "$CHECK" "$W/root/docs/specs/feat2/" 2>&1); code=$?
  if [ "$2" = "0" ] && [ "$code" = "0" ]; then echo "OK    $1"
  elif [ "$2" != "0" ] && [ "$code" != "0" ] && echo "$out" | grep -q "$3"; then echo "OK    $1 (detectado: $3)"
  else echo "FALHA $1 (exit=$code)"; echo "$out" | head -8; FAILS=$((FAILS+1)); fi
}
FAILS=0
expect "handoff completo passa" 0 "" "true"
expect "DA sem decisão" 1 "H1 DA-002" "sed -i 's/| decidido | ADR-003 |/| pendente | ADR-003 |/' \$W/root/docs/specs/feat2/03-architecture.md"
expect "ADR sem reversibilidade" 1 "H9 ADR-002" "sed -i 's/\*\*Reversibilidade:\*\* mão dupla//' \$W/root/docs/adr/ADR-002.md"
expect "ajustar sem dono e prazo" 1 "H6" "sed -i 's/dono: time de pedidos; prazo: 2026-12-15//' \$W/root/docs/specs/feat2/03-architecture.md"
expect "trocar sem PERF" 1 "H5" "sed -i 's/PERF-001/PERF-XXX/g' \$W/root/docs/specs/feat2/03-architecture.md"
expect "PERF com execuções insuficientes" 1 "H5 PERF-001" "sed -i 's/^- repeticoes: 3/- repeticoes: 1/' \$W/root/docs/specs/feat2/evidence/perf/PERF-001.md"
expect "FF sem teste" 1 "H10 FF-001" "rm -f \$W/root/tests/architecture/FF-001_banco_por_servico.test.ts"
expect "RNF sem QAS" 1 "H7" "sed -i 's/| RNF-001 | QAS-001 |/| RNF-001 | |/' \$W/root/docs/specs/feat2/03-architecture.md"
expect "risco sem dono" 1 "H11" "sed -i 's/| time de pedidos | teste/|  | teste/' \$W/root/docs/specs/feat2/03-architecture.md"
expect "seção obrigatória ausente" 1 "H13 seção obrigatória ausente: Segurança" "sed -i 's/^## Segurança\$/## Outra coisa/' \$W/root/docs/specs/feat2/03-architecture.md"
expect "tecnologia na spec sem RC" 1 "H2" "echo 'O sistema publica o evento no Kafka.' >> \$W/root/docs/specs/feat2/02-spec.md"
expect "padrão sem QAS" 1 "H12" "sed -i 's/^- Database per Service · QAS-001 · /- Database per Service · /' \$W/root/docs/specs/feat2/03-architecture.md"
expect "ADR citada inexistente" 1 "H9 ADR-009" "sed -i 's/| DA-001 | notificação assíncrona | decidido | ADR-002 |/| DA-001 | notificação assíncrona | decidido | ADR-009 |/' \$W/root/docs/specs/feat2/03-architecture.md"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
