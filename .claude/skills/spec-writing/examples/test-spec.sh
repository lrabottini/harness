#!/usr/bin/env bash
CPF_TESTE="529.982.247-""25"
# Teste reproduzível do spec_check.py: a especificação completa passa; cada quebra plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/spec_check.py"
EX="$SKILL/examples/02-spec.complete.md"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
F="$W/spec.md"
mk(){ cp "$EX" "$F"; }
run(){ python3 "$CHECK" "$F" --requirements /dev/null --all 2>&1; }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "especificação completa passa (exit 0)" || { fail "completa reprovada"; echo "$out" | head -4; }

check(){ mk; eval "$2"; out=$(run); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "campo pessoal sem classe" "sed -i 's/| id_cliente | texto | obrigatório | pessoal | 5 anos |/| id_cliente | texto | obrigatório | | 5 anos |/' \"\$F\"" "Qual a classe de dado de ‘id_cliente’"
check "tecnologia escrita na spec" "sed -i '0,/^## 4. Regras de negócio/s//Usa PostgreSQL para guardar o pedido.\n\n## 4. Regras de negócio/' \"\$F\"" "A linha cita"
check "CPF real na especificação" "printf 'Exemplo com CPF $CPF_TESTE.\n' >> \"\$F\"" "A especificação contém"
check "especificação sem RF" "sed -i '/^### RF-00/d' \"\$F\"" "Nenhum RF foi descrito"
check "critério de aceite fora do formato" "sed -i 's/^- RF-001: Dado o pedido P-100 com status PAGO e 2 unidades do item X-1, Quando o cliente cancela, Então o status é CANCELADO e o saldo de X-1 aumenta em 2./- RF-001: Cliente cancela e o saldo volta./' \"\$F\"" "Escreva o critério de aceite de RF-001"
check "RNF sem SLI e SLO numéricos" "sed -i 's/^- RNF-001: SLI é o percentil 95.*/- RNF-001: a resposta deve ser rápida./' \"\$F\"" "não tem SLI e SLO numéricos"
check "decisão para arquitetura sem status" "sed -i 's/| DA-001 | Mecanismo de envio assíncrono da notificação | RNF-002 | | pendente |/| DA-001 | Mecanismo de envio assíncrono da notificação | RNF-002 | | |/' \"\$F\"" "Qual o status de DA-001"
check "termo vago em comportamento" "sed -i 's/falha de envio mantém a notificação pendente para nova tentativa./falha de envio mantém a notificação pendente e a retenta rapidamente./' \"\$F\"" "não são verificáveis"
check "erro sem condição" "sed -i 's/PED-409: pedido não pode ser cancelado, quando o status é ENVIADO e a janela de 24 horas do boleto terminou./PED-409: pedido não pode ser cancelado./' \"\$F\"" "não diz em que condição ocorre"
check "requisito fora da rastreabilidade" "sed -i '/^RF-002 → RN-001 → MSG-001 → CEN-003/d' \"\$F\"" "RF-002 não aparece na rastreabilidade"
check "decisão de arquitetura sem RNF" "sed -i 's/| DA-002 | Forma de garantir a entrega efetiva de MSG-001 | RNF-002 | | pendente |/| DA-002 | Forma de garantir a entrega efetiva de MSG-001 | | | pendente |/' \"\$F\"" "não está ligada a nenhum RNF"
check "norma sem linguagem normativa" "sed -i '/^## 3. Comportamentos por RF/a O sistema deve registrar o cancelamento.' \"\$F\"" "Use DEVE"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
