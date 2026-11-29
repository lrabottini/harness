#!/usr/bin/env bash
# Teste reproduzível do ciclo de segurança: antes da correção reprova; depois da correção e da reexecução aprova;
# cada quebra plantada no estado final é detectada com a mensagem esperada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
EX="$SKILL/examples/feature-exemplo"
F_REL="docs/specs/TKT-1-demo"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
S="$SKILL/scripts"
R="$F_REL/evidence/seguranca"

setup(){ rm -rf "$W/p"; cp -r "$EX" "$W/p"; rm -rf "$W/p/docs/security/registro.json" "$W/p/docs/security/vulns" "$W/p/docs/security/envio-correcao.md" "$W/p/docs/retro"; cd "$W/p"; }
antes(){  python3 "$S/sec_run.py" --feature-dir "$F_REL" --semgrep "$R/raw-antes/semgrep.json" --gitleaks "$R/raw-antes/gitleaks.json" --deps "$R/raw-antes/deps.json" --zap "$R/raw-antes/zap.json" --abuse-junit "$R/raw-antes/abuse-junit.xml" >/dev/null && python3 "$S/sec_triage.py" --feature-dir "$F_REL" --root . --today 2026-12-02 >/dev/null; }
depois(){ python3 "$S/sec_run.py" --feature-dir "$F_REL" --semgrep "$R/raw-depois/semgrep.json" --gitleaks "$R/raw-depois/gitleaks.json" --deps "$R/raw-depois/deps.json" --zap "$R/raw-depois/zap.json" --abuse-junit "$R/raw-depois/abuse-junit.xml" >/dev/null && python3 "$S/sec_triage.py" --feature-dir "$F_REL" --root . --today 2026-12-05 >/dev/null; }
check_final(){ python3 "$S/security_check.py" --feature-dir "$F_REL" --root . --today 2026-12-05 --all 2>&1; }

# 1. antes da correção: reprova e cria vulnerabilidades com dono e FAL
setup; antes
out=$(python3 "$S/security_check.py" --feature-dir "$F_REL" --root . --today 2026-12-02 --all 2>&1); c=$?
[ $c -eq 1 ] && echo "$out" | grep -qF "bloqueia o G6" && ok "antes da correção: G6 reprovado com vulnerabilidades críticas e altas" || fail "antes da correção não reprovou (exit $c)"
[ -f docs/security/vulns/VULN-001.md ] && [ -f docs/retro/falhas/FAL-001.md ] && ok "cada vulnerabilidade tem solicitação de correção e escape tem FAL" || fail "solicitações ou FAL ausentes"

# 2. depois da correção e reexecução: aprova (com ressalvas) e fecha o que foi corrigido
setup; antes; depois
out=$(check_final); c=$?
[ $c -eq 0 ] && ok "depois da correção: G6 aprovado (exit 0)" || { fail "depois da correção reprovou"; echo "$out" | head -8; }
grep -q "resolvida-verificada" docs/security/registro.md && ok "vulnerabilidade corrigida e verificada pela reexecução" || fail "correção não foi verificada"
grep -q "status: tratada" docs/retro/falhas/FAL-001.md && ok "falha de retroalimentação marcada como tratada na resolução" || fail "FAL não foi marcada como tratada"
grep -q "ACAO-" docs/retro/falhas/FAL-001.md && ok "ação na fase de origem continua aberta para a skill revisar a regra" || fail "ação de origem ausente"

mut(){ # descrição, comando de mutação no estado final, texto esperado
  setup; antes; depois; ( eval "$2" ) 2>/dev/null
  out=$(check_final); 
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
mut "caso P1 sem teste" "sed -i 's/AUT_002/AUT_X02/g; s/AUT-002/AUT-X02/g' tests/seguranca/test_seguranca.py" "SEC-AUT-002 ("
mut "caso P1 não executado" "sed -i '/SEC_AUT_003/d' $R/raw-depois/abuse-junit.xml; python3 $S/sec_run.py --feature-dir $F_REL --semgrep $R/raw-depois/semgrep.json --gitleaks $R/raw-depois/gitleaks.json --deps $R/raw-depois/deps.json --zap $R/raw-depois/zap.json --abuse-junit $R/raw-depois/abuse-junit.xml >/dev/null; python3 $S/sec_triage.py --feature-dir $F_REL --root . --today 2026-12-05 >/dev/null" "não foi executado nesta rodada"
mut "ameaça de elevação apontando para caso que permite" "sed -i 's/| SEC-AUT-002 |/| SEC-AUT-001 |/' docs/specs/TKT-1-demo/05-security.md && python3 $S/sec_catalog.py --feature-dir $F_REL >/dev/null" "não verifica recusa"
mut "SBOM ausente" "rm -f $R/sbom.json" "Não há SBOM"
mut "DAST sem escopo" "rm -f $R/escopo-dast.md" "rodou sem escopo"
mut "DAST apontando para produção" "sed -i 's#alvo: https://paridade.exemplo (ambiente de paridade)#alvo: https://producao.exemplo#' $R/escopo-dast.md" "aponta para produção"
mut "segredo sem rotação" "rm -f docs/security/rotacao.md" "não há registro de rotação"
mut "falso positivo sem prova" "python3 -c \"import json;p='docs/security/registro.json';d=json.load(open(p));k=[k for k,v in d['vulns'].items() if v['categoria']=='criptografia'][0];d['vulns'][k]['status']='falso-positivo';d['vulns'][k]['motivo_escalonamento']='';json.dump(d,open(p,'w'))\"" "falso positivo sem prova"
mut "escape sem FAL" "python3 -c \"import json;p='docs/security/registro.json';d=json.load(open(p));[v.__setitem__('fal',None) for v in d['vulns'].values() if v['categoria']=='criptografia']; json.dump(d,open(p,'w'))\"" "escapou de solution-architecture"
mut "FAL com causa a definir" "true" "a definir"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
