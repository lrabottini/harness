# Gestão de mudança (ITIL 4)

ITIL organiza a mudança por tipo, com autorização proporcional ao risco. Mapeamento para o harness:

| Tipo ITIL | Exemplo | Autorização | No harness |
|---|---|---|---|
| Padrão (pré-aprovada) | Ajuste de texto sem efeito | Pré-autorizada pelo tipo | Fluxo trivial |
| Normal | Feature ou mudança de comportamento | Comitê de mudança (CAB) ou dono de sistema | Fluxo completo com portões |
| Emergencial | Correção de incidente em produção | Gerente de incidente, revisão posterior | Fluxo de bug com revisão posterior obrigatória, conduzido pela `incident-response` |

## Change Request e AR no fluxo
- **CR** (mudança de spec, aprovada pelo dono da spec) e **AR** (questionamento da arquitetura) são mudanças formais. O flow_check.py bloqueia qualquer CR ou AR aberto depois da implementação.
- Mudança emergencial entra com registro de exceção e revisão posterior em até um dia útil.

## Papel do CAB
Quando a feature afeta várias equipes ou serviço compartilhado, o portão G7 é decidido em comitê, com registro da decisão.
