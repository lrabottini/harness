#!/usr/bin/env bash
EMAIL_TESTE="joao.silva@""gmail.com"
# Teste reproduzível do tests_check.py: caso completo passa; cada falha plantada é detectada com a mensagem esperada.
set -u
SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL_DIR/scripts/tests_check.py"
CEN="$SKILL_DIR/../test-scenarios/examples/04-test-scenarios.complete.md"
EX="$SKILL_DIR/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }

# 1. caso completo: sem bloqueante (exit 0)
python3 "$CHECK" --tests "$EX/tests/complete" --cenarios "$CEN" --evidence "$EX/red-evidence.complete.txt" >/dev/null 2>&1
[ $? -eq 0 ] && ok "caso completo passa (exit 0)" || fail "caso completo reprovado"

# 2. caso incompleto: reprovado (exit 1)
python3 "$CHECK" --tests "$EX/tests/incomplete" --cenarios "$CEN" --evidence "$EX/red-evidence.incomplete.txt" >/dev/null 2>&1
[ $? -eq 1 ] && ok "caso incompleto reprovado (exit 1)" || fail "caso incompleto aprovado"

# 3. mutações do caso completo: cada uma deve produzir a mensagem esperada
prepare(){ rm -rf "$W/t" "$W/ev.txt"; cp -r "$EX/tests/complete" "$W/t"; cp "$EX/red-evidence.complete.txt" "$W/ev.txt"; }
mutate(){ # descrição, comando de mutação (roda em $W), trecho esperado na saída
  prepare; ( cd "$W" && eval "$2" ) ; out=$(python3 "$CHECK" --tests "$W/t" --cenarios "$CEN" --evidence "$W/ev.txt" --all 2>&1)
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
U="t/unitarios/test_regras_cancelamento.py"
mutate "CEN-001 sem teste vinculado" "sed -i 's/CEN-001/CEN-x01/g' $U" "CEN-001 (P1) não tem teste"
mutate "teste desativado sem ticket" "sed -i 's/^def test_cancela_pedido_pago_e_devolve_estoque/@pytest.mark.skip\ndef test_cancela_pedido_pago_e_devolve_estoque/' $U" "Teste desativado sem ticket"
mutate "asserção trivial" "sed -i 's/assert estoque\[\"X-1\"\] == 7/assert True/' $U" "Asserção trivial"
mutate "espera fixa (sleep)" "sed -i 's/^def test_cancela_pedido_pago_e_devolve_estoque():/&\n    time.sleep(1)/' $U; sed -i '1i import time' $U" "Espera fixa"
mutate "captura de erro vazia" "printf '\ndef test_extra():\n    try:\n        pass\n    except Exception:\n        pass\n    assert True\n' >> $U" "captura de erro vazia"
mutate "dado pessoal no teste" "printf '\n# $EMAIL_TESTE\n' >> $U" "E-mail real"
mutate "teste sem asserção" "printf '\ndef test_sem_asserc():\n    # CEN-006\n    pedido = Pedido(\"P-1\")\n' >> $U" "Teste sem asserção"
mutate "teste sem cenário" "printf '\ndef test_solto():\n    assert True is not False\n' >> $U" "Teste sem cenário CEN-xxx"
mutate "unitário em pasta e2e" "mkdir -p t/e2e && mv $U t/e2e/" "unitário, mas o teste está em pasta"
mutate "red sem falha do CEN-011" "sed -i '/CEN-011/d' ev.txt" "CEN-011 não aparece na evidência"
mutate "red por erro de setup" "sed -i 's/AssertionError/ModuleNotFoundError/' ev.txt" "erro de setup"
mutate "red sem evidência" "rm -f ev.txt" "A evidência de red não existe"
mutate "teste aleatório sem seed" "printf '\nimport random\n' >> $U; printf '\n# CEN-002\ndef test_aleatorio():\n    x = random.randint(1, 9)\n    assert x > 0\n' >> $U" "aleatoriedade sem seed"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
