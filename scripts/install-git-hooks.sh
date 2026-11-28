#!/usr/bin/env bash
# Instala pre-commit e pre-push locais (segunda camada, vale também para commits feitos sem o agente).
set -euo pipefail
root="$(git rev-parse --show-toplevel)"
cat > "$root/.git/hooks/pre-commit" <<'H'
#!/usr/bin/env bash
python3 .claude/hooks/scanner.py --staged || { echo "Commit bloqueado: PII/segredo."; exit 1; }
python3 scripts/gate.py --quick
H
cat > "$root/.git/hooks/pre-push" <<'H'
#!/usr/bin/env bash
python3 scripts/gate.py --all
H
chmod +x "$root/.git/hooks/pre-commit" "$root/.git/hooks/pre-push"
echo "Git hooks instalados."
