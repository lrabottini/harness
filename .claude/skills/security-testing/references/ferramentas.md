# Ferramentas: como rodar e como entregar o resultado ao sec_run.py

O agente executa cada ferramenta no ambiente local ou de paridade, salva a saída em JSON e passa o arquivo ao `sec_run.py`. Nenhuma ferramenta é executada contra produção ou terceiros.

| Finalidade | Ferramenta | Comando de exemplo | Entrada no sec_run |
|---|---|---|---|
| SAST | Semgrep | `semgrep scan --config auto --json -o evidence/seguranca/raw/semgrep.json src/` | `--semgrep` |
| Segredos | Gitleaks | `gitleaks detect --report-format json --report-path evidence/seguranca/raw/gitleaks.json` | `--gitleaks` |
| Dependências (.NET) | dotnet | `dotnet list package --vulnerable --include-transitive --format json` convertido ao formato `dependencies` | `--deps` |
| Dependências (Python) | pip-audit | `pip-audit -f json -o evidence/seguranca/raw/deps.json` | `--deps` (converter se preciso) |
| Dependências (Node) | npm audit | `npm audit --json > evidence/seguranca/raw/deps-npm.json` (converter) | `--deps` |
| SBOM | Syft ou CycloneDX | `syft dir:. -o cyclonedx-json > evidence/seguranca/sbom.json` | `--sbom` |
| DAST | OWASP ZAP baseline | `zap-baseline.py -t https://paridade.exemplo -J evidence/seguranca/raw/zap.json` | `--zap` |
| Casos de abuso | test-execution | `dotnet test --logger "junit;LogFilePath=evidence/seguranca/raw/abuse-junit.xml" --filter "FullyQualifiedName~SEC"` | `--abuse-junit` |

## Regras de execução
- **Escopo do DAST antes do primeiro comando**: `escopo-dast.md` com alvo de paridade, autorização e janela.
- **Versões registradas**: a saída inclui a versão da ferramenta e a regra. Sem isso o achado não se reproduz.
- **Saída bruta é guardada**, em `raw-<data>/`, para auditoria. O normalizado vem do sec_run.

## Conversão de formatos que não são o padrão
O sec_run aceita o formato de dependências `{"dependencies": [{"name", "version", "manifest", "vulns": [{"id", "severity", "fix_versions"}]}]}`. Ferramentas com outro formato são convertidas por um passo explícito, registrado no `execucao` da test-execution, para não haver conversão silenciosa.
