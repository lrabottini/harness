#!/usr/bin/env bash
# Teste reproduzível do scenarios_check.py: o caso completo deve passar e cada lacuna plantada deve ser detectada.
set -u
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL_DIR/scripts/scenarios_check.py"
SPEC="$SKILL_DIR/../spec-writing/examples/02-spec.complete.md"
COMPLETE="$SKILL_DIR/examples/04-test-scenarios.complete.md"
INCOMPLETE="$SKILL_DIR/examples/04-test-scenarios.incomplete.md"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
run(){ python3 "$CHECK" "$1" --spec "$SPEC" --arch "$W/none.md" --json 2>/dev/null; }

# 1. completo passa
out=$(run "$COMPLETE"); code=$?
if [ "$code" = "0" ]; then ok "caso completo passa (exit 0)"; else fail "caso completo reprovado"; echo "$out" | head -5; fi

# 2. incompleto reprova
out=$(run "$INCOMPLETE")
if [ $? -ne 0 ]; then ok "caso incompleto reprovado"; else fail "caso incompleto aprovado"; fi

# 3. mutações do caso completo: cada uma deve gerar a lacuna esperada
mutate(){ # descrição, sed/perl de mutação, item esperado
  cp "$COMPLETE" "$W/m.md"; eval "$2" "$W/m.md"
  out=$(run "$W/m.md")
  if echo "$out" | grep -q "$3"; then ok "$1 -> detectado ($3)"; else fail "$1 -> não detectado ($3)"; fi
}
mutate "erro declarado sem cenário (PED-409)" "perl -0pi -e 's/resposta PED-409 e status do pedido permanece ENVIADO/resposta recusada e status do pedido permanece ENVIADO/; s/entao: resposta PED-409, status ENVIADO/entao: resposta recusada, status ENVIADO/; s/PED-409/RECUSA/g' " "OP-001.PED-409"
mutate "RF sem negativo" "perl -0pi -e 's/categoria: negativo\n- prioridade: P1\n- risco: 9\n- dado: pedido P-101/categoria: positivo\n- prioridade: P1\n- risco: 9\n- dado: pedido P-101/; s/AUT-Cliente, RF-001/AUT-Cliente, RN-001/' " "RF-001"
mutate "mensagem sem duplicidade" "perl -0pi -e 's/tecnica: duplicidade\n- nivel: integracao\n- categoria: borda\n- prioridade: P1\n- risco: 9\n- dado: o consumidor/tecnica: regressao\n- nivel: integracao\n- categoria: borda\n- prioridade: P1\n- risco: 9\n- dado: o consumidor/' " "MSG-001.garantia"
mutate "autorização sem papel Operação" "perl -0pi -e 's/AUT-Operação/AUT-Outro/g; s/usuário de operação autenticado/usuário autenticado/g; s/a operação cancela P-200/o usuário cancela P-200/g' " "AUT-Operação"
mutate "transição sem cenário (PAGO→CANCELADO)" "perl -0pi -e 's/(ESTADO-PAGO[\s\S]*?- tecnica: )transicao-estado/\$1regressao/' " "transição PAGO"
mutate "oráculo vago" "perl -0pi -e 's/entao: status do pedido é CANCELADO e saldo de X-1 passa a 7/entao: o cancelamento funciona corretamente/' " "CEN-001.entao"
mutate "dado real no cenário" "perl -0pi -e 's/massa: pedido P-100, item X-1 e cliente C-881 \(factories sintéticas\)/massa: cliente joao.silva\@gmail.com/' " "documento"
mutate "pirâmide invertida (e2e demais)" "sed -i 's/nivel: unitario/nivel: e2e/; s/nivel: integracao/nivel: e2e/' " "pirâmide"
mutate "LGPD sem cenário (id_cliente)" "perl -0pi -e 's/campo id_cliente/campo cliente/g; s/o valor C-881/o valor C-881/g' " "LGPD.id_cliente"
mutate "SLO sem carga" "perl -0pi -e 's/RNF-001, OP-001\n- tecnica: carga/RNF-009, OP-001\n- tecnica: carga/g' " "RNF-001"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
