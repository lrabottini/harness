# 05 · Segurança — TKT-1-demo

## Modelo de ameaças (STRIDE e LINDDUN)
| ID | Fronteira | Componente | Ameaça (STRIDE/LINDDUN) | Controle | Teste (SEC) | Status |
|---|---|---|---|---|---|---|
| AMEA-001 | cliente → API | OP-001 | Elevation of privilege: cliente cancela pedido de outro | autorização por objeto no servidor | SEC-AUT-002 | mitigada |
| AMEA-002 | cliente → API | OP-001 | Tampering: entrada com payload de injeção | validação por allowlist e consulta parametrizada | SEC-INJ-001 | mitigada |
| AMEA-003 | serviço → log | cancelamento | Disclosure: id_cliente em log (LINDDUN: Disclosure) | mascaramento de id_cliente | SEC-LGP-001 | mitigada |
| AMEA-004 | pipeline → repositório | dependências | Tampering: pacote com versão vulnerável | SBOM e versões fixadas | SEC-DEP-001 | em andamento |
