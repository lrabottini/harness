#!/usr/bin/env bash
# Teste reproduzível do skill_lint.py: as skills reais passam; cada violação plantada numa cópia é detectada.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mk(){ rm -rf "$W/r"; mkdir -p "$W/r"; cp -r "$ROOT/.claude" "$ROOT/scripts" "$W/r/"; }
lint(){ python3 "$W/r/scripts/skill_lint.py" --root "$W/r" --skill "$1" 2>&1; }

mk; out=$(python3 "$W/r/scripts/skill_lint.py" --root "$W/r" 2>&1); c=$?
[ $c -eq 0 ] && echo "$out" | tail -1 | grep -q "0 bloqueantes · 0 importantes" && ok "as skills reais passam sem bloqueante nem importante" || { fail "skills reais com pendência"; echo "$out" | tail -6; }

check(){ # descrição, skill, código python de mutação (variáveis: p = caminho do SKILL.md, s = texto), texto esperado
  mk; S="$W/r/.claude/skills/$2/SKILL.md"
  python3 - "$S" <<PY
import sys, re, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
$3
p.write_text(s, encoding="utf-8")
PY
  out=$(lint "$2"); if echo "$out" | grep -qF "$4"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $4)"; echo "$out" | head -4; fi; }

check "name diferente da pasta" code-review 's = s.replace("name: code-review", "name: outra-coisa", 1)' "difere da pasta"
check "description acima de 1024" code-review 's = re.sub(r"(?m)^(description:.*)$", lambda m: m.group(1) + " x" * 400, s, count=1)' "máximo 1024"
check "description acima de 800 (importante)" code-review 's = re.sub(r"(?m)^(description:.*)$", lambda m: m.group(1) + " texto" * 20, s, count=1)' "dilui o acionamento"
check "description sem indicação de uso" test-scenarios 's = re.sub(r"(?m)^description:.*$", "description: Projeta casos de teste a partir da especificação aprovada.", s, count=1)' "sem indicação de quando usar"
check "corpo com mais de 500 linhas" spec-writing 's = s + ("\nlinha de enchimento" * 520)' "máximo 500"
check "menos de 3 passos numerados" spec-writing 's = re.sub(r"(?m)^(\s*)\d+\.\s+", r"\1- ", s)' "passo(s) numerado(s)"
check "sem seção de recuperação" test-execution 's = re.sub(r"## Recuperação de falhas.*?(?=\n## )", "", s, flags=re.S)' "falta a seção de recuperação"
check "recuperação com 'tente de novo'" test-execution 's = re.sub(r"(?m)^(\| [^|]+ \| [^|]+ \| )[^|]+( \|)$", r"\1Tente de novo\2", s)' "'tente de novo' não é recuperação"
check "recuperação com menos de 3 falhas" sdlc-flow 'i = s.index("## Recuperação de falhas"); j = s.index("## Retroalimentação"); bloco = s[i:j].splitlines(); s = s[:i] + "\n".join(bloco[:5]) + "\n\n" + s[j:]' "mínimo 3"
check "script citado inexistente" lgpd-privacy-review 's = s + "\nRode `scripts/nao_existe.py` para conferir.\n"' "script citado não existe"
check "referência citada inexistente" code-review 's = s + "\nVer `references/nao-existe.md`.\n"' "referência citada não existe"
check "sem seção Fronteira (importante)" security-testing 's = re.sub(r"## Fronteira.*?(?=\n## )", "", s, count=1, flags=re.S)' "falta a seção ‘Fronteira’"
check "retroalimentação sem harness-feedback (importante)" feature-development 's = s.replace("harness-feedback", "outra-skill")' "não cita a skill harness-feedback"
check "comando específico de SO (python3)" code-review 's = s + "\nRode `python3 scripts/gate.py` para conferir.\n"' "específico de sistema"
check "comando específico de SO (py -3)" code-review 's = s + "\nRode `py -3 scripts/gate.py` para conferir.\n"' "específico de sistema"
mk; echo '{}' > "$W/r/.claude/skills/code-review/.mcp.json"; out=$(lint code-review)
echo "$out" | grep -q ".mcp.json dentro da skill" && ok ".mcp.json dentro de skill -> detectado" || fail ".mcp.json em skill não detectado"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
