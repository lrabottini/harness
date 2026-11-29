# Revisões de especialistas

O conteúdo técnico do harness (referências, procedimentos, limites) foi escrito sem revisão de quem pratica cada especialidade. Este registro torna a lacuna visível e mensurável: cada `SKILL.md` e cada referência tem o(s) papel(éis) que devem revisá-lo, e a revisão fica **desatualizada** se o arquivo mudar depois.

## Como funciona
- `docs/reviews/escopos.json`: quem deve revisar o quê (por skill e por arquivo).
- `docs/reviews/registro.json`: as revisões feitas, com o hash do arquivo no momento da revisão. O hash ignora a diferença entre CRLF e LF.
- `python scripts/review_status.py --root .`: cobertura por papel. `--detalhe` lista as pendências.

## Pedir uma revisão
Entregue ao especialista a lista dos arquivos do papel dele (`python scripts/review_status.py --root . --detalhe`), com o checklist abaixo. Ele aponta erros, o harness corrige por PR, e depois **registra**:

    python scripts/review_status.py --root . --registrar .claude/skills/security-testing/references/ferramentas.md --papel AppSec --revisor <id-do-revisor> --observacao "ok com ajustes na tabela de severidade"

O `revisor` é um identificador (ex.: usuário do GitHub) ou o papel; evite dados pessoais desnecessários. Registre depois do ajuste, não antes: a revisão vale para o conteúdo atual.

## Checklists por papel
| Papel | O que conferir |
|---|---|
| AppSec | Mapeamentos WSTG, ASVS e ATT&CK corretos; matriz de severidade e prazos; escopo e ética do DAST; SBOM e rotação de segredos; o que o guard não cobre |
| DPO/Jurídico | Artigos da LGPD citados; direitos do art. 18; conteúdo do art. 48; base legal; retenção; nenhum prazo regulatório fixado no harness |
| SRE | Níveis de severidade, papéis do incidente, postmortem sem culpa, mitigação, métricas de detecção e restauração, SLO de estabilidade |
| Arquiteto | Padrões, ATAM, modelo de capacidade, fitness functions, ADR e reversibilidade |
| QA | Técnicas de projeto de teste, pirâmide, oráculos, mutação, estabilidade e quarentena |
| Engenharia sênior | Revisão de código, fluxo de entrega, refatoração, complexidade, sugestões |
| Analista de requisitos | EARS, ISO/IEC/IEEE 29148, elicitação, spec por exemplo, spec-driven development |
| Documentação técnica | Diátaxis, docs como código, changelog, runbook |

## Meta
Cobertura mínima combinada com o dono do harness (`--minimo`). Enquanto for baixa, trate o conteúdo técnico como **não revisado**.
