#!/usr/bin/env bash
# Teste reproduzível do governance_check.py: o repositório atual passa; cada violação plantada numa cópia é detectada.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; GC="$ROOT/scripts/governance_check.py"
PY=python3; command -v python3 >/dev/null 2>&1 || PY=python
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/r"
mk(){ rm -rf "$R"; mkdir -p "$R/docs/guardrails" "$R/.claude/hooks"; cd "$ROOT"
  cp README.md CLAUDE.md SECURITY.md CONTRIBUTING.md .gitattributes "$R/"; cp -r .github "$R/"
  cp docs/instalacao.md docs/compatibilidade.md docs/onboarding.md docs/decisoes-pendentes.md "$R/docs/"
  cp docs/guardrails/enforcement.md docs/guardrails/limites-do-guard.md docs/guardrails/managed-settings.exemplo.json "$R/docs/guardrails/"
  cp .claude/settings.json "$R/.claude/"; }
gc(){ $PY "$GC" --root "$R" --today "${TODAY:-2026-12-05}" --all 2>&1; }
mk; out=$(gc); c=$?
[ $c -eq 0 ] && ok "repositório atual passa (exit 0)" || { fail "repositório atual reprovado"; echo "$out" | head -6; }
check(){ mk; ( cd "$R" && eval "$2" ) >/dev/null 2>&1; out=$(gc); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; echo "$out" | head -4; fi; }
check "SECURITY.md ausente" "rm SECURITY.md" "SECURITY.md: arquivo obrigatório ausente"
check "CONTRIBUTING.md ausente" "rm CONTRIBUTING.md" "CONTRIBUTING.md: arquivo obrigatório ausente"
check "CODEOWNERS com dono de exemplo" "echo '* @sua-org/harness-owners' > .github/CODEOWNERS" "dono de exemplo"
check "CODEOWNERS sem regra para .claude" "printf '/docs/ @alguem\n' > .github/CODEOWNERS" "nenhuma regra cobre /.claude/"
check "CODEOWNERS sem nenhum dono" "printf '# vazio\n' > .github/CODEOWNERS" "nenhuma regra cobre"
check "hooks na configuração versionada" "python3 -c \"import json;d=json.load(open('.claude/settings.json',encoding='utf-8'));d['hooks']={'PreToolUse':[]};json.dump(d,open('.claude/settings.json','w',encoding='utf-8'))\"" "hooks na configuração versionada"
check "wrapper de SO obsoleto presente" "echo x > .claude/hooks/guard.cmd" "wrapper de SO obsoleto"
check "workflow sem macOS" "sed -i 's/, macos-latest//; s/macos/xx/' .github/workflows/harness-selftest.yml" "não cobre macos"
check "workflow sem o executor único" "sed -i 's/run-all-tests.py/outra-coisa.py/' .github/workflows/harness-selftest.yml" "não usa scripts/run-all-tests.py"
check "workflow sem jobs" "printf 'name: x\non: push\n' > .github/workflows/release-plugin.yml" "sem ‘on:’ ou ‘jobs:’"
check "exemplo de política diverge do settings.json" "python3 -c \"import json;d=json.load(open('docs/guardrails/managed-settings.exemplo.json',encoding='utf-8'));d['permissions']['deny'].append('Read(./novo)');json.dump(d,open('docs/guardrails/managed-settings.exemplo.json','w',encoding='utf-8'))\"" "regras deny diferem"
check "SECURITY.md com texto de preenchimento" "echo 'Contato: <defina o canal>' >> SECURITY.md" "texto de preenchimento"
check "documento esperado ausente" "rm docs/instalacao.md" "docs/instalacao.md: documento esperado ausente"
check "sem LICENSE e sem decisão registrada" "sed -i 's/Licen/Xxxxx/g' docs/decisoes-pendentes.md" "sem licença e sem decisão registrada"
mk; echo "MIT" > "$R/LICENSE"; out=$(gc); echo "$out" | grep -q "LICENSE" && fail "LICENSE presente gerou pendência" || ok "LICENSE presente: sem pendência de licença"
mk; TODAY=2027-06-01 out=$(gc); echo "$out" | grep -q "verificada há mais de 90 dias" && ok "compatibilidade antiga (mais de 90 dias) -> detectada" || fail "compatibilidade antiga não detectada"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
