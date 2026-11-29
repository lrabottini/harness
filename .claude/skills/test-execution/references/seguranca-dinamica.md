# Fronteira com a segurança dinâmica

A análise dinâmica de segurança (DAST, fuzzing, ferramentas de varredura contra um ambiente em execução) é responsabilidade única da skill `security-testing`, com portão próprio (G6). Esta skill **não** avalia achados de DAST: ter dois verificadores para o mesmo assunto produziria vereditos contraditórios e daria a quem executa dois lugares para argumentar.

## O que esta skill faz com segurança
- Executa a suíte inteira, e os testes de abuso `SEC-xxx` que a `test-implementation` escreveu a partir do catálogo da `security-testing` rodam como testes comuns: aparecem no JUnit, são classificados e entram na cobertura e na estabilidade.
- Se um teste `SEC-xxx` falha, a falha é classificada como qualquer outra. Falha de classe regra num caso de abuso é vulnerabilidade confirmada: a `security-testing` a registra como VULN e a envia ao dono da correção.

## O que fica com a `security-testing`
Escopo e autorização do DAST, execução das ferramentas (SAST, segredos, dependências, DAST), triagem e severidade contextual, registro de vulnerabilidades, SBOM e rotação de segredos. Ver `security-testing/references/dast-escopo-e-etica.md`.

## Regra
Nenhuma evidência de DAST é exigida nem lida em `evidence/` desta skill. Se a feature tem DAST, ele vive em `evidence/seguranca/` e é conferido pelo `security_check.py`.
