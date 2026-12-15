#!/usr/bin/env bash
# Teste reproduzível: criação atômica, recusa de segredo e PII, e cada quebra plantada detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DIR="$(cd "$SKILL/.." && pwd)"
NEW="$SKILL/scripts/papercut_new.py"; CHECK="$SKILL/scripts/papercut_check.py"
EX="$SKILL/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/r"
mk(){ rm -rf "$R"; cp -r "$EX/projeto-completo" "$R"; }
chk(){ python3 "$CHECK" --root "$R" --skills "$SKILLS_DIR" --today 2026-12-05 --all 2>&1; }
novo(){ python3 "$NEW" --root "$1" --skill spec-writing --componente verificador --severidade media --titulo "${2:-atrito}" \
  --tentei "rodar spec_check sobre o exemplo completo" --esperava "saída 0, como o exemplo documenta" --aconteceu "o verificador reprovou o exemplo" \
  --sugestao "alinhar a regra ao exemplo e cobrir com teste" --evidencia "spec_check saída 1" --data 2026-12-05 2>&1; }

mk; out=$(chk); c=$?
[ $c -eq 0 ] && ok "papercuts completos passam (exit 0)" || { fail "completos reprovados"; echo "$out" | head -4; }
out=$(python3 "$CHECK" --root "$EX/projeto-incompleto" --skills "$SKILLS_DIR" --today 2026-12-05 --all 2>&1); c=$?
[ $c -eq 1 ] && ok "papercuts incompletos reprovados (exit 1)" || fail "incompletos aprovados"

# criação sequencial e válida
mk; novo "$R" "primeiro" >/dev/null; novo "$R" "segundo" >/dev/null
[ -f "$R/docs/retro/papercuts/PC-007.md" ] && [ -f "$R/docs/retro/papercuts/PC-008.md" ] && ok "números sequenciais a partir do maior existente" || fail "numeração incorreta"
out=$(chk); c=$?; [ $c -eq 0 ] && ok "papercut criado pelo script passa no verificador" || { fail "criado reprovado"; echo "$out" | head -4; }

# concorrência: 8 criações simultâneas, nenhuma sobrescreve outra
rm -rf "$W/c"; mkdir -p "$W/c"
for i in 1 2 3 4 5 6 7 8; do ( novo "$W/c" "concorrente-$i" >/dev/null ) & done; wait
n=$(ls "$W/c/docs/retro/papercuts" | wc -l | tr -d ' '); u=$(grep -h '^# PC-' "$W/c/docs/retro/papercuts"/*.md | sed 's/.*· //' | sort -u | wc -l | tr -d ' ')  # tr: o wc do macOS preenche com espaços
[ "$n" = "8" ] && [ "$u" = "8" ] && ok "8 criações simultâneas: 8 arquivos, 8 conteúdos distintos" || fail "colisão de papercuts ($n arquivos, $u títulos distintos)"

# recusa de segredo e PII, sem repetir o valor
CHAVE="AKIA""QWERTY123456ABCD"; EMAIL="joao.silva@""gmail.com"
out=$(python3 "$NEW" --root "$W/s" --skill spec-writing --componente verificador --severidade media --titulo t --tentei "usei $CHAVE no teste" --esperava "esperava funcionar normal" --aconteceu "o erro apareceu na execução" --sugestao "corrigir a regra do verificador" --evidencia "linha 3" 2>&1); c=$?
[ $c -eq 3 ] && ! echo "$out" | grep -q "$CHAVE" && [ ! -d "$W/s/docs/retro/papercuts" -o -z "$(ls "$W/s/docs/retro/papercuts" 2>/dev/null)" ] && ok "segredo recusado, valor não repetido e nada gravado" || fail "segredo não recusado corretamente (exit $c)"
out=$(python3 "$NEW" --root "$W/s" --skill spec-writing --componente verificador --severidade media --titulo t --tentei "o contato $EMAIL falhou" --esperava "esperava funcionar normal" --aconteceu "o erro apareceu na execução" --sugestao "corrigir a regra do verificador" --evidencia "linha 3" 2>&1); c=$?
[ $c -eq 3 ] && ok "dado pessoal recusado" || fail "e-mail real não recusado (exit $c)"
out=$(python3 "$NEW" --root "$W/s" --skill spec-writing --componente banco --severidade media --titulo t --tentei a --esperava b --aconteceu c --sugestao d --evidencia e 2>&1); c=$?
[ $c -eq 2 ] && ok "componente inválido recusado" || fail "componente inválido aceito"

check(){ mk; ( cd "$R/docs/retro/papercuts" && eval "$2" ) 2>/dev/null; out=$(chk); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "campo obrigatório ausente" "sed -i '/^- correcao_sugerida:/d' PC-001.md" "não tem o campo ‘correcao_sugerida’"
check "skill inexistente" "sed -i 's/^- skill: spec-writing/- skill: skill-fantasma/' PC-001.md" "não existe"
check "status inválido" "sed -i 's/^- status: nova/- status: aberta/' PC-001.md" "Status ‘aberta’ inválido"
check "promoção para FAL inexistente" "sed -i 's/promovida_para: FAL-001/promovida_para: FAL-099/' PC-003.md" "FAL-099"
check "descartada sem motivo" "sed -i '/^- motivo:/d' PC-005.md" "descartada sem motivo"
check "duplicata de papercut inexistente" "sed -i 's/duplicata_de: PC-001/duplicata_de: PC-077/' PC-006.md" "PC-077"
check "resolvida sem referência" "sed -i '/^- resolvida_em:/d' PC-004.md" "sem ‘resolvida_em’"
check "campo narrativo vago" "sed -i 's/^- o_que_tentei:.*/- o_que_tentei: tbd/' PC-001.md" "está vago"
check "nova há mais de 7 dias" "sed -i 's/^- data: 2026-12-03/- data: 2026-11-20/' PC-001.md" "nova há"
check "triada há mais de 14 dias" "sed -i 's/^- data: 2026-12-01/- data: 2026-11-10/' PC-002.md" "triada há"
check "segredo dentro do arquivo" "printf -- '- nota: chave $CHAVE\n' >> PC-001.md" "contém"
check "três papercuts abertos no mesmo componente" "for n in 7 8; do cp PC-001.md PC-00\$n.md; sed -i \"s/PC-001/PC-00\$n/\" PC-00\$n.md; done" "Promova para FAL"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
