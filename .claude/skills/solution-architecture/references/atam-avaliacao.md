# Avaliação de arquitetura (ATAM)

O ATAM (Architecture Tradeoff Analysis Method), de Kazman, Klein e Clements (SEI, 2000), avalia se uma arquitetura atende aos atributos de qualidade mais importantes, e onde os atributos entram em conflito.

## Etapas
1. **Apresentação**: objetivo do negócio e restrições.
2. **Apresentação da arquitetura**: visões, decisões e padrões.
3. **Árvore de utilidade**: atributos de qualidade refinados em cenários concretos, com prioridade (importância para o negócio × dificuldade).
4. **Análise das abordagens**: para os cenários de maior prioridade, quais decisões os suportam e quais os ameaçam.
5. **Brainstorming de cenários** com os stakeholders.
6. **Análise final**: pontos de sensibilidade (decisões que afetam um atributo), pontos de compromisso (decisões que afetam dois atributos em sentidos opostos) e riscos.
7. **Apresentação dos resultados.**

## Como o harness usa
- A árvore de utilidade é o `quality-scenarios.md` (QAS) com prioridade.
- Pontos de compromisso são registrados como ADR com reversibilidade, e não resolvidos no escuro.
- O `check_handoff.py` verifica que cada RNF relevante tem decisão ou cenário associado.

## Quando aplicar a versão completa
Sistema crítico, com muitos atributos em conflito, ou decisão cara de reverter. Para decisão local, a versão reduzida é uma árvore de utilidade com dois ou três cenários.

## Armadilhas
- Avaliação sem stakeholders do negócio: a prioridade vira opinião de arquiteto.
- Lista de riscos sem dono e sem ação.
- Tratar o ATAM como aprovação. Ele revela trade-offs; a decisão é de quem assume o risco.
