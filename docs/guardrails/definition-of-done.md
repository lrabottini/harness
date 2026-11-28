# Definition of Done (portões de qualidade)

| Portão | Critério | Quem valida |
|---|---|---|
| G0 Requisitos | `gap_check.py` sem lacuna bloqueante; todo requisito com origem, confiança e critério de aceite; conflitos entre fontes resolvidos; fora de escopo explícito | Agente + PO |
| G1 Especificação | RFs/RNFs/RNs com ID; aprovada | **Humano (PO/Tech Lead)** |
| G2 Arquitetura | ADR(s) registrados; riscos e alternativas; aprovada | **Humano (Arquiteto/Tech Lead)** |
| G3 Cenários | `scenarios_check.py` sem lacuna bloqueante: cada RF com positivo e negativo; cada erro, mensagem, transição e papel com cenário; oráculo com valor; massa sintética; pirâmide e PII verificados | Agente + QA |
| G4 Testes (red) | `tests_check.py` sem bloqueante: vínculo com CEN, asserção não trivial, sem skip sem ticket, sem espera fixa, dados sintéticos, evidência de red válida (falha pela regra, não por setup) | Agente + QA |
| G5 Implementação (green) | Gate `--all` verde; cobertura ≥ `coverage_min`; sem warnings novos | CI |
| G6 Segurança/LGPD | Zero críticos/altos abertos; achados médios com plano; `06-lgpd.md` completo | Auditores + DPO se aplicável |
| G6b Review | Veredito do `code-reviewer` sem bloqueadores | Agente independente |
| G7 PR | Evidências anexadas; aprovação de humano ≠ autor; CODEOWNERS | **Humano** |

Evidências obrigatórias em `docs/specs/<feature>/evidence/`: saída dos testes, relatório de cobertura, SAST/deps, resumo do review.
