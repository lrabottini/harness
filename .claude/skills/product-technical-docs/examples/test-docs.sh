#!/usr/bin/env bash
CPF_TESTE="529.982.247-""25"
# Teste reproduzível do docs_check.py: a documentação completa passa; a incompleta reprova; cada quebra é detectada.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/docs_check.py"
EX="$SKILL/examples/feature-exemplo"
INC="$SKILL/examples/incompleto"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
R="$W/root"
mk(){ rm -rf "$R"; cp -r "$EX" "$R"; }
run(){ ( cd "$R" && python3 "$CHECK" --feature-dir docs/specs/TKT-1-demo --root . --today 2026-12-05 --all 2>&1 ); }

mk; out=$(run); c=$?
[ $c -eq 0 ] && ok "documentação completa passa (exit 0)" || { fail "completa reprovada"; echo "$out" | head -4; }
out=$(python3 "$CHECK" --feature-dir "$INC/docs/specs/TKT-1-demo" --root "$INC" --today 2026-12-05 --all 2>&1); c=$?
[ $c -eq 1 ] && ok "documentação incompleta reprovada (exit 1)" || fail "incompleta aprovada"

check(){ mk; ( cd "$R" && eval "$2" ) 2>/dev/null; out=$(run); if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi; }
check "seção obrigatória do resumo ausente" "sed -i '/## Impacto e migração/,\$d' docs/specs/TKT-1-demo/product.md" "seção ‘impacto e migracao’"
check "flag documentada inexistente" "sed -i 's/- \`novo_cancelamento\`: liga/- \`flag_fantasma\`: liga/' docs/specs/TKT-1-demo/product.md" "documenta a flag ‘flag_fantasma’"
check "changelog sem Unreleased" "sed -i 's/## \[Unreleased\]/## 1.1.0/' CHANGELOG.md" "## [Unreleased]"
check "feature ausente no changelog" "sed -i 's/TKT-1-demo: cancelamento/outro: cancelamento/' CHANGELOG.md" "não aparece no CHANGELOG"
check "variável lida e não documentada" "printf 'import os\nX = os.getenv(\"PEDIDOS_NOVA\")\n' >> src/pedidos/config.py" "variável ‘PEDIDOS_NOVA’"
check "segredo com valor no .env.example" "printf 'API_TOKEN=abc123\n' >> .env.example" "parece segredo"
check "link quebrado" "printf '\n[x](nao-existe.md)\n' >> docs/tech/cancelamento.md" "não aponta para arquivo existente"
check "diagrama mermaid sem fechamento" "printf '\n\`\`\`mermaid\nflowchart LR\n  A --> B\n' >> docs/tech/cancelamento.md" "não fecha o bloco"
check "data relativa no resumo" "sed -i 's/O cliente cancela o próprio pedido/Amanhã o cliente cancela o próprio pedido/' docs/specs/TKT-1-demo/product.md" "depende de quando é lido"
check "dado pessoal real no resumo" "printf 'Teste com CPF $CPF_TESTE.\n' >> docs/specs/TKT-1-demo/product.md" "contém"
check "operação sem contrato publicado" "rm -rf docs/specs/TKT-1-demo/contracts" "não há contrato"
check "seção obrigatória do runbook ausente" "sed -i '/^## Rollback/,/^## Flags/{/^## Flags/!d}' docs/runbooks/pedidos.md" "não tem a seção ‘rollback’"
check "débito sem ticket" "sed -i 's/ Débito conhecido: TKT-22, validação de cupom no cancelamento./ Débito conhecido sem ticket./' docs/specs/TKT-1-demo/product.md" "débito"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
