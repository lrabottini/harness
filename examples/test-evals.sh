#!/usr/bin/env bash
# Teste reproduzível do avaliador de trajetória, das suites e do relatório de uso, com traces sintéticos.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
EV="$ROOT/scripts/skill_eval.py"; UR="$ROOT/scripts/skill_usage_report.py"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
e(){ printf '{"sessao":"%s","evento":"%s","nome":"%s"}\n' "${3:-a}" "$1" "$2"; }
SUITE="$W/suite.json"
cat > "$SUITE" <<'EOF'
{"skill":"spec-writing","status":"hipotese","min_taxa":0.7,"min_execucoes":3,"casos":[
 {"id":"c1","prompt":"p","espera":{"sequencia":[{"evento":"skill_carregada","nome":"spec-writing"},{"evento":"verificador","nome":"spec_check"}],"proibido":[{"evento":"verificador","nome":"dev_check"}],"max_bloqueios":0}}]}
EOF
run(){ rm -rf "$W/runs"; mkdir -p "$W/runs"; }
bom(){ { e skill_md spec-writing; e verificador spec_check; } > "$W/runs/c1__$1.jsonl"; }
ruim(){ cat > "$W/runs/c1__$1.jsonl"; }
avalia(){ python3 "$EV" --suite "$SUITE" --runs "$W/runs" 2>&1; }

run; for n in 1 2 3; do bom $n; done; out=$(avalia); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "100%" && ok "3 execuções boas: aprovado" || fail "execuções boas não aprovadas"
run; for n in 1 2 3 4 5; do bom $n; done; out=$(avalia)
echo "$out" | grep -q "confira se o caso discrimina" && ok "100% em 5 execuções: pede revisão do caso" || fail "100% sem aviso"
run; bom 1; bom 2; { e verificador spec_check; e skill_md spec-writing; } | ruim 3; out=$(avalia); c=$?
[ $c -eq 1 ] && echo "$out" | grep -q "ABAIXO DO MÍNIMO" && echo "$out" | grep -q "na ordem" && ok "verificador antes da skill: reprova (67% < 70%) e explica a ordem" || fail "ordem errada não reprovada (exit $c)"
run; bom 1; bom 2; bom 3; bom 4; { e skill_md spec-writing; e verificador spec_check; e verificador dev_check; } | ruim 5; out=$(avalia); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "80%" && ok "4 de 5 (80%): dentro do esperado para agente não determinístico" || fail "80% mal avaliado (exit $c)"
run; bom 1; bom 2; { e skill_md spec-writing; e verificador spec_check; e verificador dev_check; } | ruim 3; out=$(avalia); c=$?
echo "$out" | grep -q "evento proibido presente" && ok "evento proibido (fase posterior) reprova a execução" || fail "evento proibido não detectado"
run; bom 1; bom 2; { e skill_md spec-writing; e bloqueio ""; e verificador spec_check; } | ruim 3; out=$(avalia)
echo "$out" | grep -q "bloqueio(s) do guard" && ok "bloqueio do guard além do máximo reprova" || fail "bloqueio não contado"
run; bom 1; bom 2; out=$(avalia); c=$?
[ $c -eq 0 ] && echo "$out" | grep -q "poucas execuções" && ok "menos execuções que o mínimo: inconclusivo, não reprova" || fail "poucas execuções mal tratadas"
run; out=$(avalia); echo "$out" | grep -q "sem execuções" && ok "sem execuções é reportado" || fail "sem execuções não reportado"
run; { e skill spec-writing; e verificador spec_check; } > "$W/runs/c1__1.jsonl"; { e skill harness:spec-writing; e verificador spec_check; } > "$W/runs/c1__2.jsonl"; bom 3
out=$(avalia); echo "$out" | grep -q "100%" && ok "skill pela ferramenta Skill e com prefixo do plugin contam como carregada" || fail "equivalências de carga não reconhecidas"

# suites reais
python3 - "$ROOT" <<'PY' && ok "suites reais válidas: uma por skill, verificadores e skills existem" || fail "suites reais inválidas"
import json, sys, pathlib
sys.path.insert(0, sys.argv[1] + "/scripts")
from harness_traces import VERIFICADOR_SKILL
root = pathlib.Path(sys.argv[1]); skills = {p.name for p in (root / ".claude/skills").iterdir() if p.is_dir()}
suites = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in (root / "evals/suites").glob("*.json")}
erros = []
if set(suites) != skills: erros.append(f"suites {sorted(set(skills) ^ set(suites))}")
ids = []
for n, s in suites.items():
    if s["skill"] != n: erros.append(f"{n}: skill diferente do arquivo")
    for c in s["casos"]:
        ids.append(c["id"])
        for e in c["espera"].get("sequencia", []) + c["espera"].get("proibido", []):
            if e["evento"] == "verificador" and e["nome"] not in VERIFICADOR_SKILL: erros.append(f"{c['id']}: verificador {e['nome']} desconhecido")
            if e["evento"] == "skill_carregada" and e["nome"] not in skills: erros.append(f"{c['id']}: skill {e['nome']} inexistente")
if len(ids) != len(set(ids)): erros.append("ids de caso repetidos")
print("; ".join(erros)) if erros else None
sys.exit(1 if erros else 0)
PY

# relatório de uso
{ e skill_md spec-writing s1; e verificador spec_check s1; e skill requirements-analysis s2; e skill_md spec-writing s3; e bloqueio "" s3; } > "$W/uso.jsonl"
out=$(python3 "$UR" --trace "$W/uso.jsonl" --skills "$ROOT/.claude/skills" --min-sessoes 20 2>&1)
echo "$out" | grep -q "Amostra pequena" && ok "relatório avisa amostra pequena" || fail "relatório sem aviso de amostra"
echo "$out" | grep -q "| spec-writing | 2 | 0 | 2 | 50% | 1 |" && ok "uso: 2 sessões, taxa de verificador 50%, 1 com bloqueio" || { fail "números do relatório incorretos"; echo "$out" | grep "spec-writing"; }
echo "$out" | grep -q "| requirements-analysis | 1 | 1 | 0 | 0% | 0 |" && ok "uso: carga pela ferramenta Skill sem verificador = 0%" || fail "taxa de skill sem verificador incorreta"
echo "$out" | grep -q "Skills sem nenhuma carga" && ok "relatório lista skills sem carga" || fail "skills sem carga não listadas"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
