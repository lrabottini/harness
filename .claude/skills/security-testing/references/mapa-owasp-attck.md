# Mapa de referências: WSTG, ASVS, ATT&CK e CWE

Cada tipo de caso de segurança tem um mapeamento em `schema/security-rules.json`. A tabela abaixo explica o uso.

| Tipo | WSTG | ASVS | ATT&CK | CWE |
|---|---|---|---|---|
| autorizacao | WSTG-ATHZ-04 (IDOR/BOLA) | V4 controle de acesso | T1190 (explorar aplicação pública) | CWE-639 |
| autenticacao | WSTG-ATHN | V2 autenticação | T1078 (contas válidas) | CWE-287 |
| injecao | WSTG-INPV-05 | V5 validação e codificação | T1190 | CWE-89 |
| xss | WSTG-INPV-01 | V5 validação e codificação | T1190 | CWE-79 |
| segredo | WSTG-CONF | V2 e V6 | T1552 (credenciais não protegidas) | CWE-798 |
| dependencia | WSTG-CONF (componentes) | V14 configuração | T1195 (comprometer cadeia de suprimentos) | CWE-1104 |
| criptografia | WSTG-CRYP | V6 criptografia | T1600 (enfraquecer criptografia) | CWE-327 |
| configuracao | WSTG-CONF | V14 | T1562 (degradar defesas) | CWE-16 |
| lgpd | WSTG-ERRH e WSTG-CONF (exposição) | V7 log e V8 dados | sem técnica direta | CWE-532 |

## Como usar
- **WSTG (OWASP Web Security Testing Guide):** roteiro do teste. O ID é a referência para quem executa o caso manualmente ou em DAST.
- **ASVS (OWASP Application Security Verification Standard):** o requisito verificável. Relatório de cobertura por capítulo.
- **ATT&CK (MITRE):** a técnica que um adversário usaria. Usado para priorizar e para descrever o cenário de ataque, não para medir cobertura.
- **CWE:** a fraqueza do código. É o campo que a ferramenta de análise estática já preenche; a triagem usa para deduplicar e agrupar.

Os IDs de WSTG e ASVS devem ser conferidos contra a versão vigente antes de cada revisão do schema.
