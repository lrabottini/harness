#!/usr/bin/env bash
EMAIL_TESTE="joao.silva@""gmail.com"
# Teste reproduzível do dev_check.py: a mudança completa passa; cada violação plantada é detectada.
# Cada caso roda numa cópia do projeto de exemplo, para não alterar o original.
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$SKILL/scripts/dev_check.py"
EX="$SKILL/examples"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
mkproj(){ rm -rf "$W/proj"; cp -r "$EX/feature-exemplo" "$W/proj"; cp "$EX/mudanca-completa.patch" "$W/p.patch"; cp "$EX/commits-complete.txt" "$W/c.txt"; }
run(){ python3 "$CHECK" --feature-dir "$W/proj/docs/specs/TKT-1-demo" --repo "$W/proj" --diff-file "$W/p.patch" --branch "$1" --commits-file "$W/c.txt" --all 2>&1; }
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }

mkproj
out=$(run "feat/TKT-1-cancelamento"); c=$?
[ $c -eq 0 ] && ok "mudança completa passa (exit 0)" || { fail "mudança completa reprovada"; echo "$out" | head -5; }

check(){ # descrição, comando de mutação (em $W), texto esperado, branch (opcional)
  mkproj; ( cd "$W" && eval "$2" )
  out=$(run "${4:-feat/TKT-1-cancelamento}")
  if echo "$out" | grep -qF "$3"; then ok "$1 -> detectado"; else fail "$1 -> não detectado (esperado: $3)"; fi
}
check "branch protegida" "true" "branch protegida" "main"
check "mensagem fora do padrão" "printf 'ajustes\n' > c.txt" "Conventional Commits"
check "arquivo fora do escopo" "printf 'diff --git a/src/x/y.py b/src/x/y.py\n--- /dev/null\n+++ b/src/x/y.py\n@@ -0,0 +1 @@\n+x=1\n' >> p.patch" "fora do escopo declarado"
check "harness alterado pela feature" "printf 'diff --git a/.claude/settings.json b/.claude/settings.json\n--- a/.claude/settings.json\n+++ b/.claude/settings.json\n@@ -1 +1 @@\n-a\n+b\n' >> p.patch" "parte do harness"
check "asserção removida" "printf 'diff --git a/tests/unitarios/t.py b/tests/unitarios/t.py\n--- a/tests/unitarios/t.py\n+++ b/tests/unitarios/t.py\n@@ -1 +1 @@\n-    assert x == 1\n+    pass\n' >> p.patch" "remove 1 asserção"
check "exceção engolida (uma linha)" "printf 'diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n@@ -0,0 +1 @@\n+    try: f()\n+    except Exception: pass\n' >> p.patch" "engole exceção"
check "exceção engolida (duas linhas)" "printf 'diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n@@ -0,0 +1,2 @@\n+    except Exception:\n+        pass\n' >> p.patch" "engole exceção"
check "TODO sem ticket" "printf 'diff --git a/src/b.py b/src/b.py\n--- a/src/b.py\n+++ b/src/b.py\n@@ -0,0 +1 @@\n+# TODO depois\n' >> p.patch" "TODO ou FIXME sem ticket"
check "e-mail real no código" "printf 'diff --git a/src/c.py b/src/c.py\n--- a/src/c.py\n+++ b/src/c.py\n@@ -0,0 +1 @@\n+email = \"$EMAIL_TESTE\"\n' >> p.patch" "E-mail real"
check "dado pessoal em log" "printf 'diff --git a/src/d.py b/src/d.py\n--- a/src/d.py\n+++ b/src/d.py\n@@ -0,0 +1 @@\n+logger.info(id_cliente)\n' >> p.patch" "registra ‘id_cliente’"
check "migração destrutiva" "printf 'diff --git a/migrations/V3.sql b/migrations/V3.sql\n--- /dev/null\n+++ b/migrations/V3.sql\n@@ -0,0 +1 @@\n+DROP TABLE pedido_antigo;\n' >> p.patch" "alteração destrutiva"
check "quebra de contrato sem ADR" "printf 'diff --git a/openapi.yaml b/openapi.yaml\n--- a/openapi.yaml\n+++ b/openapi.yaml\n@@ -1 +1 @@\n-    type: string\n+    type: integer\n' >> p.patch" "quebrar consumidor"
check "CR aberto" "mkdir -p proj/docs/specs/TKT-1-demo/changes; printf '# CR-001\nStatus: aberto\n' > proj/docs/specs/TKT-1-demo/changes/CR-001.md" "CR-001.md está aberto"
check "AR aberto (arquitetura não respondeu)" "mkdir -p proj/docs/specs/TKT-1-demo/changes; printf '# AR-001\nStatus: aberto\n' > proj/docs/specs/TKT-1-demo/changes/AR-001.md" "AR-001.md aguarda decisão da arquitetura"
check "premissa refutada sem AR" "printf 'PRE-001: refutada, medição de 2026-12-03 mostrou 3x o volume previsto\n' > proj/docs/specs/TKT-1-demo/evidence/premissas.md" "PRE-001 foi refutada"
check "fitness function falhando sem AR" "printf 'FAILED tests/architecture/FF-001_banco_por_servico.test.ts - serviço acessa banco de outro serviço\n' > proj/docs/specs/TKT-1-demo/evidence/test-run.txt" "FF-001 falha na evidência"
check "dependência nova sem ADR" "printf 'diff --git a/src/pedidos/pedidos.csproj b/src/pedidos/pedidos.csproj\n--- a/src/pedidos/pedidos.csproj\n+++ b/src/pedidos/pedidos.csproj\n@@ -1 +1,2 @@\n+    <PackageReference Include=\"Newtonsoft.Json\" Version=\"13.0.1\" />\n' >> p.patch" "adiciona dependência sem ADR"
check "novo ponto de integração sem AR" "printf 'diff --git a/src/pedidos/notifica.cs b/src/pedidos/notifica.cs\n--- /dev/null\n+++ b/src/pedidos/notifica.cs\n@@ -0,0 +1 @@\n+var c = new HttpClient();\n' >> p.patch" "ponto de integração"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
