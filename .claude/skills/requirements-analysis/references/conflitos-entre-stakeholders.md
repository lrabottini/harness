# Conflitos entre stakeholders

Conflito entre fontes é normal: o time de operação quer uma coisa, o financeiro outra, o cliente uma terceira. O erro é o agente escolher. O BABOK (IIBA) trata a resolução de conflitos como responsabilidade do analista, com a decisão do patrocinador.

## Fluxo
1. **Registrar** o conflito na seção de conflitos, com as duas versões e as fontes.
2. **Analisar** o impacto de cada versão: quem ganha, quem perde, o que muda no sistema.
3. **Levar ao decisor** com as opções e o impacto, sem recomendar como se a decisão fosse técnica.
4. **Registrar a decisão** com o decisor, a data e o motivo. A decisão vira requisito confirmado.
5. **Comunicar** a decisão a quem perdeu, com o motivo.

## Regras
- O agente não resolve conflito de regra de negócio. O `gap_check.py` marca como bloqueante.
- Conflito entre fonte técnica e fonte de negócio pode ser defeito da fonte técnica: pergunte ao dono da regra, não ao código.
- Conflito sem decisor identificado é o primeiro problema a resolver.
