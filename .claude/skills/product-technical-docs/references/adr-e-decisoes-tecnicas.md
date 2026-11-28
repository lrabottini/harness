# ADR e decisões técnicas documentadas

Michael Nygard propôs o registro de decisão arquitetural (ADR): uma nota curta com contexto, decisão, consequências. A forma MADR acrescenta opções consideradas e critérios.

## O que documentar como ADR
Escolha de tecnologia, mudança de padrão de integração, decisão de consistência, mudança de contrato com quebra, dependência nova com licença ou risco.

## Estrutura mínima
Título, status (proposto, aceito, substituído), contexto, decisão, consequências (positivas e negativas), reversibilidade e data de revisão.

## Relação com o harness
O modelo está em `templates/adr.md` do harness. O `check_handoff.py` confere reversibilidade e revisão. A documentação técnica referencia o ADR, e não repete a justificativa.
