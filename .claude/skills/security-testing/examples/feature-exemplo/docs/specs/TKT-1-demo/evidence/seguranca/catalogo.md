# Catálogo de segurança — TKT-1-demo
Cada caso vira teste automatizado com o SEC-xxx no nome ou em comentário, em tests/seguranca/.
Esperado: `nega` = o sistema deve recusar; `permite` = deve funcionar; `nao-vaza` = não expõe o dado; `presente` = controle ou evidência existe.

| ID | Origem | Descrição | Esperado | Prioridade | WSTG | ASVS | ATT&CK | CWE |
|---|---|---|---|---|---|---|---|---|
| SEC-AUT-001 | AUT-Cliente | Cliente executa ‘Cancelar pedido próprio’: deve ser permitido e registrado | permite | P1 | WSTG-ATHZ-04 (IDOR/BOLA) | V4 controle de acesso | T1190 | CWE-639 |
| SEC-AUT-002 | AUT-Cliente | Cliente tenta ‘Cancelar pedido de outro’ sem permissão: deve negar sem revelar existência | nega | P1 | WSTG-ATHZ-04 (IDOR/BOLA) | V4 controle de acesso | T1190 | CWE-639 |
| SEC-AUT-003 | AUT-Operação | Operação executa ‘Cancelar pedido próprio’: deve ser permitido e registrado | permite | P1 | WSTG-ATHZ-04 (IDOR/BOLA) | V4 controle de acesso | T1190 | CWE-639 |
| SEC-AUT-004 | AUT-Operação | Operação executa ‘Cancelar pedido de outro’: deve ser permitido e registrado | permite | P1 | WSTG-ATHZ-04 (IDOR/BOLA) | V4 controle de acesso | T1190 | CWE-639 |
| SEC-AUTH-001 | OP-001 | OP-001 sem credencial ou com token adulterado/expirado: deve recusar | nega | P1 | WSTG-ATHN (autenticação) | V2 autenticação | T1078 | CWE-287 |
| SEC-INJ-001 | OP-001 | OP-001 com payload de injeção nas entradas (SQL, comando, caracteres de controle): deve tratar sem executar | nega | P1 | WSTG-INPV-05 (SQL e NoSQL) | V5 validação e codificação | T1190 | CWE-89 |
| SEC-XSS-001 | OP-001 | OP-001 com marcação de script nas entradas refletidas em resposta ou tela: deve codificar | nao-vaza | P1 | WSTG-INPV-01 (XSS refletido) | V5 validação e codificação | T1190 | CWE-79 |
| SEC-LGP-001 | DADO-id_cliente | O campo id_cliente não aparece em log, erro ou resposta indevida | nao-vaza | P1 | WSTG-ERRH e WSTG-CONF (exposição) | V7 log e V8 dados | sem técnica direta | CWE-532 |
| SEC-LGP-002 | DADO-data_cancelamento | O campo data_cancelamento não aparece em log, erro ou resposta indevida | nao-vaza | P1 | WSTG-ERRH e WSTG-CONF (exposição) | V7 log e V8 dados | sem técnica direta | CWE-532 |
| SEC-DEP-001 | CADEIA | SBOM (CycloneDX) gerado para o artefato e dependências versionadas | presente | P2 | WSTG-CONF (componentes) | V14 configuração | T1195 | CWE-1104 |
| SEC-SEG-001 | SEGREDOS | Varredura de segredos no histórico do diff e no repositório: nenhum achado sem rotação | presente | P1 | WSTG-CONF (configuração) | V2 e V6 (credenciais e criptografia) | T1552 | CWE-798 |
