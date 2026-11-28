# Segurança dinâmica: testes de abuso e DAST

A análise estática (SAST, revisão de código) não pega falha que só aparece em execução: autorização que falha com token expirado, cabeçalho ausente na resposta, injeção que passa pelo framework.

## Duas fontes de evidência
1. **Testes de abuso**, escritos a partir da matriz de autorização (ver `test-scenarios/seguranca-lgpd-cenarios.md`), executados como parte da suíte. Os cenários de categoria `seguranca` e `autorizacao` entram no relatório.
2. **DAST** (análise dinâmica de aplicação): OWASP ZAP ou Burp, contra o ambiente de paridade, nunca contra produção. Escopo e autorização do alvo são registrados antes.

## Registro em `dast.md`
```
- ferramenta: OWASP ZAP 2.15 (baseline) + testes de abuso CEN-014
- altos: 0
- justificados: 0
- médios: 2 (cabeçalhos de cache, backlog TKT-2 com prazo 2026-12-31)
```

## Regras
- **Achado alto sem justificativa bloqueia a entrega.** Justificativa é risco aceito com dono e prazo, decidido pela segurança, não por quem executou.
- **Falso positivo é registrado** com o motivo, não apagado do relatório.
- **Nunca execute DAST contra produção ou terceiros.** A análise de ameaça e o escopo são do security-testing.
