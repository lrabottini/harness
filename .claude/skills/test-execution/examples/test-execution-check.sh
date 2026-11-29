#!/usr/bin/env bash
# Teste reproduzível do execution_check.py: a evidência completa passa; cada violação plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/execution_check.py"
CFG="$SKILL/../../harness.config.json"
EX="$SKILL/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mk(){ rm -rf "$W/ev"; cp -r "$EX/evidence-complete" "$W/ev"; }
run(){ python3 "$CHECK" --evidence "$W/ev" --config "$CFG" --all 2>&1; }

mk; out=$(run); code=$?
[ $code -eq 0 ] && ok "evidência completa passa (exit 0)" || { fail "evidência completa reprovada"; echo "$out" | head -5; }

check(){ # descrição, comando de mutação (no diretório $W/ev), texto esperado
  mk; ( cd "$W/ev" && eval "$2" ) 2>/dev/null
  out=$(run)
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
check "sem JUnit XML" "rm -f junit.xml" "Não há saída JUnit XML"
check "commit ausente" "sed -i '/^- commit:/d' execucao.md" "execucao.commit"
check "commit inválido" "sed -i 's/^- commit:.*/- commit: xyz/' execucao.md" "não é um hash válido"
check "etapa inválida" "sed -i 's/^- etapa:.*/- etapa: qualquer/' execucao.md" "não existe. Use commit"
check "ordem aleatória sem seed" "sed -i 's/^- ordem:.*/- ordem: aleatoria/' execucao.md" "execucao.seed"
check "falha sem classificação" "sed -i 's#<testcase classname=\"tests.integracao.test_pedido\" name=\"test_legado_ignorado\" time=\"0.00\"><skipped message=\"TKT-1: aguarda massa de paridade\"/></testcase>#<testcase classname=\"tests.integracao.test_pedido\" name=\"test_novo\"><failure message=\"AssertionError\">x</failure></testcase>#' junit.xml" "não está classificada"
check "setup classificado como regra" "sed -i 's#<testcase classname=\"tests.integracao.test_pedido\" name=\"test_legado_ignorado\" time=\"0.00\"><skipped message=\"TKT-1: aguarda massa de paridade\"/></testcase>#<testcase classname=\"tests.integracao.test_pedido\" name=\"test_novo\"><failure message=\"ModuleNotFoundError: pedidos\">x</failure></testcase>#' junit.xml; printf '| tests.integracao.test_pedido::test_novo | regra | feature-development | x |\n' >> classificacao-falhas.md" "mas a mensagem é de setup"
check "destino errado para a classe" "printf '| tests.integracao.test_pedido::test_novo | setup | feature-development | x |\n' >> classificacao-falhas.md; sed -i 's#test_legado_ignorado\" time=\"0.00\"><skipped message=\"TKT-1: aguarda massa de paridade\"/></testcase>#test_novo\"><failure message=\"ModuleNotFoundError\">x</failure></testcase>#' junit.xml" "não é o esperado"
check "afirmação de sucesso com falha" "sed -i 's#test_legado_ignorado\" time=\"0.00\"><skipped message=\"TKT-1: aguarda massa de paridade\"/></testcase>#test_novo\"><failure message=\"AssertionError\">x</failure></testcase>#' junit.xml; printf '| tests.integracao.test_pedido::test_novo | regra | feature-development | x |\n' >> classificacao-falhas.md" "afirma sucesso"
check "cobertura de ramos abaixo do mínimo" "sed -i 's/^- ramos: .*/- ramos: 50.0/' cobertura.md" "Cobertura de ramos em 50.0%"
check "cobertura de linhas ausente" "sed -i '/^- linhas:/d' cobertura.md" "cobertura.linhas"
check "quarentena sem ticket" "sed -i 's/quarentena TKT-1, prazo 2026-12-20/quarentena, prazo 2026-12-20/' estabilidade.md" "quarentena sem ticket"
check "quarentena sem prazo" "sed -i 's/quarentena TKT-1, prazo 2026-12-20/quarentena TKT-1/' estabilidade.md" "sem prazo de saída"
check "instável sem quarentena" "sed -i 's/quarentena TKT-1, prazo 2026-12-20/instável/' estabilidade.md" "não está em quarentena nem em correção"
check "sobrevivente sem decisão" "printf '  - MUT-003 | Cancelamento.cs:9\n' >> mutacao.md" "Mutante sobrevivente sem decisão"
check "mutação abaixo do mínimo" "sed -i 's/^- mortos: .*/- mortos: 20/' mutacao.md" "Mutantes mortos em"
check "relatório de não executado ausente" "rm -f nao-executado.md" "Falta o registro do que não foi executado"
check "achado alto DAST sem justificativa" "sed -i 's/^- altos: .*/- altos: 1/; s/^- justificados: .*/- justificados: 0/' dast.md" "achado(s) alto(s)"
check "DAST ausente" "rm -f dast.md" "segurança dinâmica"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
