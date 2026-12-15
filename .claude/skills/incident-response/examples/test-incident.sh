#!/usr/bin/env bash
# Teste reproduzível do incident_check.py e do incident_new.py.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/incident_check.py"; NEW="$SKILL/scripts/incident_new.py"; EX="$SKILL/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/r"; I="$R/docs/incidentes/INC-001.md"
mk(){ rm -rf "$R"; cp -r "$EX/projeto-completo" "$R"; }
chk(){ python3 "$CHECK" --root "$R" --today "${TODAY:-2026-12-05}" --all 2>&1; }

mk; out=$(chk); c=$?
[ $c -eq 0 ] && ok "incidentes completos passam (exit 0)" || { fail "completos reprovados"; echo "$out" | head -5; }
out=$(python3 "$CHECK" --root "$EX/projeto-incompleto" --today 2026-12-05 --all 2>&1); c=$?
[ $c -eq 1 ] && ok "incidentes incompletos reprovados (exit 1)" || fail "incompletos aprovados"
out=$(python3 "$CHECK" --root "$EX/projeto-completo" --today 2026-12-05 --metricas 2>&1)
echo "$out" | grep -q "| SEV2 | 1 | 30 min | 55 min | 1/1 |" && ok "métricas: detecção 30 min e restauração 55 min no SEV2" || { fail "métricas incorretas"; echo "$out" | tail -5; }

# criador atômico
novo(){ python3 "$NEW" --root "$1" --titulo "${2:-falha}" --severidade SEV3 --classe disponibilidade --servico pedidos --comandante "dev de plantão" --impacto "lentidão no cancelamento por 10 minutos" --dados-pessoais nao --inicio 2026-12-05T10:00 --deteccao 2026-12-05T10:05 --detectada-por monitoramento 2>&1; }
mk; novo "$R" primeiro >/dev/null; [ -f "$R/docs/incidentes/INC-004.md" ] && ok "número sequencial a partir do maior existente" || fail "numeração incorreta"
out=$(chk); [ $? -eq 0 ] && ok "incidente aberto criado pelo script passa no verificador" || { fail "criado reprovado"; echo "$out" | head -4; }
rm -rf "$W/c"; mkdir -p "$W/c"; for i in 1 2 3 4 5 6 7 8; do ( novo "$W/c" "concorrente-$i" >/dev/null ) & done; wait
n=$(ls "$W/c/docs/incidentes" | wc -l | tr -d ' '); u=$(grep -h '^# INC-' "$W/c/docs/incidentes"/*.md | sed 's/.*· //' | sort -u | wc -l | tr -d ' ')  # tr: o wc do macOS preenche com espaços
[ "$n" = "8" ] && [ "$u" = "8" ] && ok "8 incidentes simultâneos: 8 arquivos distintos" || fail "colisão de incidentes ($n arquivos, $u títulos)"
CHAVE="AKIA""QWERTY123456ABCD"; EMAIL="joao.silva@""gmail.com"
out=$(python3 "$NEW" --root "$W/s" --titulo "vazou $CHAVE" --severidade SEV2 --classe seguranca --servico x --comandante y --impacto "ok ok ok" --dados-pessoais nao --inicio 2026-12-05T10:00 --detectada-por equipe 2>&1); c=$?
[ $c -eq 3 ] && ! echo "$out" | grep -q "$CHAVE" && ok "segredo recusado sem repetir o valor" || fail "segredo não recusado (exit $c)"
out=$(python3 "$NEW" --root "$W/s" --titulo "contato $EMAIL" --severidade SEV2 --classe seguranca --servico x --comandante y --impacto "ok ok ok" --dados-pessoais nao --inicio 2026-12-05T10:00 --detectada-por equipe 2>&1); [ $? -eq 3 ] && ok "dado pessoal recusado" || fail "e-mail real não recusado"
out=$(python3 "$NEW" --root "$W/s" --titulo t --severidade SEV7 --classe seguranca --servico x --comandante y --impacto "ok" --dados-pessoais nao --inicio 2026-12-05T10:00 --detectada-por equipe 2>&1); [ $? -eq 2 ] && ok "severidade inválida recusada" || fail "SEV7 aceita"

check(){ # descrição, mutação (em docs/incidentes do projeto copiado), texto esperado
  mk; ( cd "$R/docs/incidentes" && eval "$2" ) 2>/dev/null; out=$(chk); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "campo obrigatório ausente" "sed -i '/^- comandante:/d' INC-001.md" "não tem o campo ‘comandante’"
check "severidade inválida" "sed -i 's/^- severidade: SEV2/- severidade: SEV9/' INC-001.md" "Severidade ‘SEV9’ inválida"
check "mitigação anterior à detecção" "sed -i 's/^- mitigacao: 2026-12-01T10:05/- mitigacao: 2026-12-01T08:00/' INC-001.md" "é anterior a"
check "data em formato inválido" "sed -i 's/^- deteccao: 2026-12-01T09:40/- deteccao: ontem/' INC-001.md" "inválida"
check "mitigado sem ação de mitigação" "sed -i 's/^- status: aberto/- status: mitigado/; s/^- mitigacao:.*//' INC-003.md" "sem horário e ação de mitigação"
check "SEV2 fechado sem postmortem" "sed -i '/^## Postmortem/,\$d' INC-001.md; printf '## Postmortem\n' >> INC-001.md" "fechado sem postmortem"
check "postmortem sem a seção 'O que não funcionou'" "sed -i '/^### O que não funcionou/,/^### Ações/{/^### Ações/!d}' INC-001.md" "O que não funcionou"
check "sem ação do tipo prevenir" "sed -i 's/| prevenir |/| detectar |/' INC-001.md" "‘prevenir’"
check "ação sem dono nem prazo" "sed -i 's/| dev do serviço de pedidos | 2026-12-03 |/|  |  |/' INC-001.md" "não tem dono ou prazo"
TODAY=2026-12-20 out=$(chk); echo "$out" | grep -q "venceu em 2026-12-15" && ok "ação vencida -> detectado" || fail "ação vencida não detectada"
mk; sed -i 's/^- status: fechado/- status: resolvido/' "$I"; sed -i '/^## Postmortem/,$d' "$I"; printf '## Postmortem\n' >> "$I"; TODAY=2026-12-20 out=$(chk)
echo "$out" | grep -q "o prazo do postmortem" && ok "prazo do postmortem vencido (SEV2) -> detectado" || fail "prazo do postmortem não detectado"
check "dado pessoal sem DPO informado" "sed -i '/^- dpo_informado_em:/d' INC-001.md" "quando o DPO foi informado"
check "dado pessoal sem decisão sobre a ANPD" "sed -i '/^- anpd:/d' INC-001.md" "decisão sobre a comunicação à ANPD"
check "decisão da ANPD fora do formato" "sed -i 's/^- anpd: .*/- anpd: depois vemos/' INC-001.md" "não segue o formato"
check "avaliação do DPO vencida" "sed -i 's/^- status: fechado/- status: resolvido/; s/^- anpd: .*/- anpd: em avaliação até 2026-12-02/' INC-001.md" "venceu em 2026-12-02 sem decisão"
check "fechado com decisão ainda em avaliação" "sed -i 's/^- anpd: .*/- anpd: em avaliação até 2026-12-30/' INC-001.md" "fechado com a decisão ainda"
check "escapou de uma fase sem FAL" "sed -i '/^- fal:/d' INC-001.md" "não tem falha de retroalimentação"
check "FAL inexistente" "sed -i 's/^- fal: FAL-001/- fal: FAL-077/' INC-001.md" "não tem falha de retroalimentação"
check "origem sem informar" "sed -i '/^- origem:/d' INC-001.md" "não informa a fase de origem"
check "mudança emergencial sem revisão posterior" "sed -i '/^- revisao_posterior_em:/d' INC-001.md" "sem revisão posterior"
check "mudança emergencial sem registro da correção" "sed -i '/^- correcao:/d' INC-001.md" "sem registrar a correção"
check "SEV2 sem nenhuma comunicação" "sed -i '/^| 09:55 /d; /^| 14:10 /d' INC-001.md" "não registra nenhuma comunicação"
check "linguagem de culpa" "sed -i 's/^O identificador de cliente foi gravado/A culpa foi do dev: o identificador de cliente foi gravado/' INC-001.md" "linguagem de culpa"
check "erro humano como causa raiz" "sed -i 's/^A especificação listava a classe do campo/Erro humano. A especificação listava a classe do campo/' INC-001.md" "cita erro humano"
check "segurança sem a VULN relacionada" "sed -i 's/^- classe: privacidade/- classe: seguranca/; /^- vuln:/d' INC-001.md" "VULN relacionada"
check "segredo dentro do registro" "printf -- '- nota: chave $CHAVE\n' >> INC-003.md" "contém"
check "SEV1 aberto há mais de 24 horas" "sed -i 's/^- severidade: SEV3/- severidade: SEV1/; s/^- deteccao: 2026-12-05T08:10/- deteccao: 2026-12-03T08:10/' INC-003.md" "está aberto há mais de 24 horas"
check "SEV2 com linha do tempo curta" "sed -i '/^| 09:48 /d; /^| 10:05 /d' INC-001.md" "poucas linhas"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
