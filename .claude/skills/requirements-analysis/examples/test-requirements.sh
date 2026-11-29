#!/usr/bin/env bash
CPF_TESTE="529.982.247-""25"
# Teste reproduzível do gap_check.py: o exemplo completo passa; cada quebra plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/gap_check.py"
EX="$SKILL/examples/01-requirements.complete.md"
INC="$SKILL/examples/01-requirements.incomplete.md"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
F="$W/req.md"
mk(){ cp "$EX" "$F"; }
run(){ python3 "$CHECK" "$F" --all 2>&1; }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "requisitos completos passam (exit 0)" || { fail "completo reprovado"; echo "$out" | head -4; }
python3 "$CHECK" "$INC" >/dev/null 2>&1; [ $? -eq 1 ] && ok "requisitos incompletos reprovados (exit 1)" || fail "incompleto aprovado"

check(){ mk; eval "$2" ; out=$(run); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "origem apontando para fonte inexistente" "sed -i 's/origem: SRC-01 (PAG-231#descricao)/origem: SRC-99 (PAG-231#descricao)/' \"\$F\"" "cita SRC-99, que não está registrada"
check "hipótese como requisito Must" "sed -i '0,/confianca: confirmado/s//confianca: hipotese/' \"\$F\"" "O código faz isto em RF-001"
check "dado pessoal omitido no requisito" "sed -i 's/- dados_pessoais: id do cliente (pessoal, finalidade: vincular o pedido ao titular)/- dados_pessoais: nenhum/; s/- descricao: Quando o cliente cancela um pedido cancelável, o sistema deve mudar/- descricao: Quando o CPF $CPF_TESTE cancela um pedido, o sistema deve mudar/' \"\$F\"" "marcado como ‘nenhum’ dado pessoal"
check "métrica sem número" "sed -i 's/- metrica: p95 de 800 ms, por 1000 requisições por minuto/- metrica: rápido/' \"\$F\"" "não tem número"
check "conflito de fontes não resolvido" "sed -i 's/| resolvido | Gerente de Operações (SRC-04) |/| aberto | Gerente de Operações |/' \"\$F\"" "Conflito CONF-01"
check "critério de aceite fora do formato" "sed -i 's/- criterio_aceite: Dado um pedido PAGO do próprio cliente, Quando o cliente cancela, Então o status fica CANCELADO e o estoque de cada item aumenta pela quantidade pedida./- criterio_aceite: Cliente cancela e o estoque volta./' \"\$F\"" "Reescreva o critério de aceite de RF-001"
check "solução disfarçada de necessidade" "sed -i 's/enviar ao cliente uma confirmação por e-mail em até 5 minutos/enviar ao cliente uma confirmação por e-mail usando Kafka em até 5 minutos/' \"\$F\"" "cita ‘kafka’"
check "termo vago sem valor" "sed -i 's/enviar ao cliente uma confirmação por e-mail em até 5 minutos/enviar ao cliente uma confirmação por e-mail rapidamente/' \"\$F\"" "não são mensuráveis"
check "requisito sem origem" "sed -i '/^### RF-001/,/^### RF-002/{/- origem:/d}' \"\$F\"" "RF-001.origem"
check "qualidade obrigatória sem tratamento" "sed -i '/^### RNF-003/,/^### RNF-004/d' \"\$F\"" "RNF.privacidade"
check "fonte sem referência" "sed -i 's/| SRC-01 | itsm | PAG-231 |/| SRC-01 | itsm | |/' \"\$F\"" "Qual a referência da fonte SRC-01"
# spec-driven: EARS, análise de bug e escopo
check "RF fora de molde EARS" "sed -i 's/- descricao: Quando o cliente cancela um pedido cancelável, o sistema deve mudar o status para CANCELADO e devolver os itens ao estoque./- descricao: Cancelamento de pedido pelo cliente com devolução ao estoque./' \"\$F\"" "não segue um molde EARS"
mk; out=$(run); echo "$out" | grep -q "\.ears" && fail "RF em EARS gerou pendência indevida" || ok "RFs em molde EARS não geram pendência"
check "análise de bug sem o comportamento que deve permanecer" "printf '\n## Análise de bug\n- Comportamento atual: o estoque não volta após o cancelamento\n- Comportamento esperado: o estoque volta no mesmo ciclo\n' >> \"\$F\"" "comportamento que deve permanecer"
check "análise de bug sem o comportamento atual" "printf '\n## Análise de bug\n- Comportamento esperado: o estoque volta\n- Comportamento que deve permanecer: o estorno financeiro\n' >> \"\$F\"" "comportamento atual"
mk; printf '\n## Análise de bug\n- Comportamento atual: o estoque não volta após o cancelamento\n- Comportamento esperado: o estoque volta no mesmo ciclo\n- Comportamento que deve permanecer: o estorno financeiro continua igual\n' >> "$F"; out=$(run); echo "$out" | grep -q "Análise de bug" && fail "análise de bug completa gerou pendência" || ok "análise de bug completa não gera pendência"
check "spec com mais de 25 RF sugere dividir" "python3 - \"\$F\" <<'PYX'
import re, sys
p = sys.argv[1]; t = open(p, encoding='utf-8').read()
bloco = re.search(r'### RF-001.*?(?=\n### )', t, re.S).group(0)
extra = ''.join('\n' + bloco.replace('RF-001', f'RF-{100+i}').replace('Cancelar pedido', f'Cancelar pedido {i}') + '\n' for i in range(25))
t = t.replace('### RF-002', extra + '### RF-002', 1)
open(p, 'w', encoding='utf-8').write(t)
PYX" "dividir em specs menores"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
