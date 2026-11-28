# Taxonomia de achados e origem

Cada achado tem categoria. A categoria diz de qual fase é a responsabilidade de ter barrado o problema antes da revisão. Essa origem alimenta a retroalimentação.

| Categoria | O que é | Fase de origem |
|---|---|---|
| design | Solução no lugar errado, acoplamento, responsabilidade mal distribuída | solution-architecture |
| especificacao | Código faz algo que a spec não pede, ou não faz o que pede | spec-writing |
| funcionalidade | Erro de lógica, caso de borda, regra mal implementada | feature-development |
| teste | Teste que não prova, asserção fraca, teste faltando | test-implementation |
| cenario | Caso que o cenário não previu e deveria | test-scenarios |
| seguranca | Vulnerabilidade de código que o security-testing deveria ter pego | security-testing |
| privacidade | Dado pessoal em log, cópia não mapeada, retenção ausente | lgpd-privacy-review |
| desempenho | Consulta em laço, bloqueio, alocação em caminho quente | solution-architecture |
| manutencao | Nome, duplicação, complexidade, estrutura | feature-development |
| documentacao | Contrato, runbook ou release notes desatualizados | product-technical-docs |
| processo | PR grande, falta de evidência, revisão rápida demais | sdlc-flow |

## Escape
Achado alto ou bloqueador cuja origem é uma fase anterior à revisão é um **escape**: a fase de origem deveria tê-lo barrado. Escape exige FAL citando o REV-NNN e ACAO na fase de origem (`docs/guardrails/retroalimentacao.md`). O checador bloqueia escape sem FAL.

## Por que classificar
Sem origem, o achado vira "o dev errou" e nada muda no processo. Com origem, a fase responsável revisa a regra dela, e o mesmo tipo de defeito deixa de chegar à revisão.
