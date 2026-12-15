#!/usr/bin/env bash
# Teste reproduzível do gerador do plugin: gera todas as skills, preserva o .git, bloqueia .mcp.json e detecta skill perdida.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
FAILS=0
ok(){ echo "OK    $1"; }
fail(){ echo "FALHA $1"; FAILS=$((FAILS+1)); }
mkroot(){ rm -rf "$W/r"; mkdir -p "$W/r"; cp -r "$ROOT/.claude" "$ROOT/scripts" "$W/r/"; }

mkroot; out=$(python3 "$W/r/scripts/gerar-plugin.py" --versao 9.9.9 --saida "$W/out" 2>&1); c=$?
[ $c -eq 0 ] && ok "geração normal (exit 0)" || { fail "geração falhou: $out"; }
n_fonte=$(ls "$W/r/.claude/skills" | wc -l); n_plug=$(ls "$W/out/plugins/harness/skills" | wc -l)
[ "$n_fonte" = "$n_plug" ] && ok "todas as $n_fonte skills da fonte estão no plugin" || fail "skills perdidas ($n_fonte na fonte, $n_plug no plugin)"
[ -z "$(find "$W/out" -name '.mcp.json')" ] && ok "plugin sem .mcp.json" || fail ".mcp.json no plugin"
[ -z "$(find "$W/out/plugins/harness/skills" -name 'test-*.sh' -o -name 'examples' -type d | head -1)" ] && ok "exemplos e testes fora do plugin" || fail "exemplos ou testes foram para o plugin"
grep -q '"version": "9.9.9"' "$W/out/plugins/harness/.claude-plugin/plugin.json" && ok "versão gravada no plugin" || fail "versão ausente"

# versão precisa ser SemVer: um placeholder (X.Y.Z) já foi publicado como versão do plugin (PC-016)
for v in X.Y.Z latest 2.4 v2.4.0 01.2.3 ""; do
  rm -rf "$W/outv"; python3 "$W/r/scripts/gerar-plugin.py" --versao "$v" --saida "$W/outv" >/dev/null 2>&1; c=$?
  [ $c -ne 0 ] && [ ! -d "$W/outv" ] && ok "versão inválida '$v' recusada, nada gerado" || fail "versão inválida '$v' aceita (exit $c)"
done
for v in 2.4.0 0.0.0-ci 2.5.0-rc.1 1.0.0+build.5; do
  rm -rf "$W/outv"; python3 "$W/r/scripts/gerar-plugin.py" --versao "$v" --saida "$W/outv" >/dev/null 2>&1 && ok "versão SemVer '$v' aceita" || fail "versão SemVer '$v' recusada"
done
grep -q '"description": "Marketplace' "$W/out/.claude-plugin/marketplace.json" && ok "marketplace com descrição" || fail "marketplace sem descrição"
grep -q "/plugin install harness --marketplace lrabottini/harness-plugin" "$W/out/README.md" && ok "README com a linha de instalação do plugin" || fail "README sem a linha de instalação"

# hooks: sem hooks.json; guard e instaladores presentes; o instalador funciona a partir do plugin gerado
[ ! -f "$W/out/plugins/harness/hooks/hooks.json" ] && ok "plugin sem hooks.json (o registro é por instalar-hooks.py)" || fail "hooks.json ainda no plugin"
[ -f "$W/out/plugins/harness/hooks/guard.py" ] && [ -f "$W/out/plugins/harness/hooks/scanner.py" ] && [ ! -f "$W/out/plugins/harness/hooks/guard.cmd" ] && ok "guard e scanner no plugin, sem wrapper de SO" || fail "arquivos de hook incorretos"
[ -f "$W/out/instalar-hooks.py" ] && [ -f "$W/out/doctor.py" ] && [ -f "$W/out/README.md" ] && ok "instaladores e README na raiz do plugin" || fail "instaladores ausentes na raiz"
H="$W/home"; mkdir -p "$H"
python3 "$W/out/instalar-hooks.py" --escopo usuario --home "$H" --versao-claude 2.1.400 >/dev/null 2>&1 && python3 "$W/out/instalar-hooks.py" --escopo usuario --home "$H" --verificar >/dev/null 2>&1 && ok "instalador a partir do plugin gerado registra e a sonda confirma" || fail "instalador do plugin gerado falhou"
python3 "$W/out/doctor.py" --home "$H" --projeto "$W" >/dev/null 2>&1; [ $? -eq 0 ] && ok "doctor do plugin gerado: sem falhas" || fail "doctor do plugin gerado com falha"

# .git preservado
mkdir -p "$W/pub" && ( cd "$W/pub" && git init -q && git config user.email t@t && git config user.name t && echo x > a && git add a && git commit -q -m inicial )
python3 "$W/r/scripts/gerar-plugin.py" --versao 9.9.9 --saida "$W/pub" >/dev/null 2>&1
[ -d "$W/pub/.git" ] && ( cd "$W/pub" && git log --oneline | grep -q inicial ) && ok ".git e histórico preservados na regeneração" || fail "regeneração apagou o .git"

# .mcp.json em skill bloqueia
mkroot; echo '{}' > "$W/r/.claude/skills/code-review/.mcp.json"
out=$(python3 "$W/r/scripts/gerar-plugin.py" --versao 9.9.9 --saida "$W/out2" 2>&1); c=$?
[ $c -ne 0 ] && echo "$out" | grep -q ".mcp.json" && [ ! -d "$W/out2/plugins" ] && ok ".mcp.json em skill bloqueia a geração" || fail ".mcp.json não bloqueou (exit $c)"
mkroot; echo '{}' > "$W/r/.claude/agents/.mcp.json"
python3 "$W/r/scripts/gerar-plugin.py" --versao 9.9.9 --saida "$W/out3" >/dev/null 2>&1; [ $? -ne 0 ] && ok ".mcp.json em agente bloqueia a geração" || fail ".mcp.json em agente não bloqueou"

# skill sem SKILL.md é detectada (regressão do PC-004: skill perdida)
mkroot; rm "$W/r/.claude/skills/spec-writing/SKILL.md"
out=$(python3 "$W/r/scripts/gerar-plugin.py" --versao 9.9.9 --saida "$W/out4" 2>&1); c=$?
[ $c -ne 0 ] && echo "$out" | grep -q "SKILL.md ausente" && ok "skill sem SKILL.md no plugin é detectada" || fail "skill sem SKILL.md não detectada (exit $c)"
echo; [ "$FAILS" = "0" ] && echo "Todos os casos passaram." || { echo "$FAILS caso(s) falharam."; exit 1; }
