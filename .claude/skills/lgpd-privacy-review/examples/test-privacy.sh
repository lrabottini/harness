#!/usr/bin/env bash
EMAIL_TESTE="joao.silva@""gmail.com"
# Teste reproduzível do privacy_check.py: o exemplo completo passa; o incompleto reprova; cada quebra plantada é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/privacy_check.py"
EX="$SKILL/examples/feature-exemplo"
INC="$SKILL/examples/incompleto"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
D="$W/p"
mk(){ rm -rf "$D"; cp -r "$EX" "$D"; }
run(){ ( cd "$D" && python3 "$CHECK" --feature-dir docs/specs/TKT-1-demo --root . --tests tests --today 2026-12-05 --all 2>&1 ); }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "exemplo completo passa (exit 0)" || { fail "completo reprovado"; echo "$out" | head -6; }

out=$(python3 "$CHECK" --feature-dir "$INC/docs/specs/TKT-1-demo" --root "$INC" --tests tests --today 2026-12-05 --all --diff-file "$INC/mudanca-log.patch" 2>&1); c=$?
[ $c -eq 1 ] && ok "exemplo incompleto reprovado (exit 1)" || fail "incompleto aprovado"
echo "$out" | grep -qF "registra ‘id_cliente’" && ok "log com dado pessoal no diff -> detectado" || fail "log com dado pessoal no diff não detectado"

check(){ mk; ( cd "$D" && eval "$2" ) 2>/dev/null; out=$(run); if echo "$out" | grep -qF "${3:-}"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: ${3:-})"; fi; }
check "campo sem classe válida" "sed -i 's/| id_cliente | pessoal |/| id_cliente | confidencial |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem classe válida"
check "campo sem finalidade" "sed -i 's/| id_cliente | pessoal | cancelar o pedido do cliente |/| id_cliente | pessoal | |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem finalidade"
check "base legal fora da lista" "sed -i 's/| id_cliente | pessoal | cancelar o pedido do cliente | execução de contrato |/| id_cliente | pessoal | cancelar o pedido do cliente | interesse geral |/' docs/specs/TKT-1-demo/06-lgpd.md" "base legal de id_cliente"
check "sensível sem aprovação do DPO" "sed -i 's/| id_cliente | pessoal |/| id_cliente | sensivel |/; s/Sem dado sensível ou de menor nesta feature: aprovação não exigida./sem registro/' docs/specs/TKT-1-demo/06-lgpd.md" "aprovação do DPO"
check "campo sem cópias mapeadas" "sed -i '/| id_cliente | log |/d; /| id_cliente | base |/d; /| id_cliente | backup |/d' docs/specs/TKT-1-demo/06-lgpd.md" "não tem cópias mapeadas"
check "cópia guarda mais que o campo" "sed -i 's/| id_cliente | log | stack de logs | 30 dias |/| id_cliente | log | stack de logs | 9 anos |/' docs/specs/TKT-1-demo/06-lgpd.md" "mais que o prazo do campo"
check "cópia sem mecanismo de eliminação" "sed -i 's/| eliminação por ciclo de backup |/| - |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem mecanismo de eliminação"
check "retenção sem teste" "sed -i 's/| rotação do stack de logs | PRV-RET-002 |/| rotação do stack de logs | |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem teste que a prova"
check "direito do titular ausente" "sed -i '/| informação sobre a possibilidade de não consentir |/d' docs/specs/TKT-1-demo/06-lgpd.md" "não está na matriz de direitos"
check "direito negado sem justificativa" "sed -i 's/| acesso | sim | GET \/titular\/dados | PRV-DIR-02 | |/| acesso | não | GET \/titular\/dados | PRV-DIR-02 | |/' docs/specs/TKT-1-demo/06-lgpd.md" "não há justificativa"
check "consentimento sem registro" "sed -i 's/| contato_email | pessoal | enviar a confirmação do cancelamento | execução de contrato |/| contato_email | pessoal | enviar a confirmação do cancelamento | consentimento |/' docs/specs/TKT-1-demo/06-lgpd.md" "não há registro de consentimento"
check "decisão automatizada sem revisão humana" "printf '\n## Decisão automatizada (art. 20)\n| Decisão | Critérios informados | Revisão humana |\n|---|---|---|\n| ranking | cliente ativo | não |\n' >> docs/specs/TKT-1-demo/06-lgpd.md" "Decisão automatizada sem revisão humana"
check "transferência internacional sem mecanismo" "sed -i 's/| provedor de e-mail transacional | operador | contato_email | sim | não | n\/a |/| provedor de e-mail transacional | operador | contato_email | sim | sim | - |/' docs/specs/TKT-1-demo/06-lgpd.md" "sem mecanismo do art. 33"
check "operador sem contrato" "sed -i 's/| provedor de e-mail transacional | operador | contato_email | sim |/| provedor de e-mail transacional | operador | contato_email | não |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem contrato de operador"
check "anonimização reversível" "sed -i 's/| id_cliente (em logs) | tokenização | pseudonimização | sim | médio | PRV-LOG-001 |/| id_cliente (em logs) | agregação | anonimização | sim | médio | PRV-LOG-001 |/' docs/specs/TKT-1-demo/06-lgpd.md" "é reversível"
check "anonimização sem teste de reidentificação" "sed -i 's/| id_cliente (em logs) | tokenização | pseudonimização | sim | médio | PRV-LOG-001 |/| id_cliente (em logs) | agregação | anonimização | não | baixo | |/' docs/specs/TKT-1-demo/06-lgpd.md" "não tem teste de reidentificação"
check "ameaça LINDDUN sem controle" "sed -i 's/| AMEA-P-002 | F-01 | Linkability | id_cliente tokenizado em logs | PRV-LOG-001 |/| AMEA-P-002 | F-01 | Linkability | | PRV-LOG-001 |/' docs/specs/TKT-1-demo/06-lgpd.md" "Ameaça de privacidade sem controle"
check "gatilho de RIPD sem RIPD concluído" "sed -i 's/| id_cliente | pessoal | cancelar o pedido do cliente |/| id_cliente | sensivel | cancelar o pedido do cliente |/; s/RIPD necessário: não. Nenhum gatilho presente: sem dado sensível, de menor, decisão automatizada, modelo de IA ou larga escala./RIPD necessário: sim./' docs/specs/TKT-1-demo/06-lgpd.md" "RIPD concluído"
check "teste com dado real" "printf 'email = \"$EMAIL_TESTE\"\n' >> tests/privacidade/test_privacidade.py" "O teste contém"
check "incidente aberto sem decisão de ANPD" "printf '# INC-003\n- origem: spec-writing\n- detectada: security-testing\n- status: aberto\n' > docs/privacidade/incidentes/INC-003.md" "sem decisão sobre comunicação"
check "escape de incidente sem FAL" "printf '# INC-004\n- origem: spec-writing\n- detectada: security-testing\n- status: fechado\n- anpd: não necessária\n' > docs/privacidade/incidentes/INC-004.md" "escapou de spec-writing"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
