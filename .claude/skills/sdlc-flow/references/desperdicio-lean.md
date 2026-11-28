# Desperdício (Lean, adaptado a software)

Womack e Jones (*Lean Thinking*) descrevem o desperdício como o que não agrega valor. Os sete desperdícios da produção, aplicados ao fluxo de software:

| Desperdício | Em software | Onde aparece no fluxo |
|---|---|---|
| Superprodução | Código ou documento que ninguém usa | Spec sem demanda real; funcionalidade além do escopo |
| Espera | Item parado na fila | Revisão aguardando revisor; aprovação aguardando PO |
| Transporte | Passar informação entre ferramentas e pessoas | Requisito em um documento e spec em outro |
| Processamento excessivo | Mais controle do que o risco pede | Portão humano para mudança trivial |
| Estoque | Trabalho em andamento sem entrega | WIP acima do limite |
| Movimento | Trocas de contexto | Muitas tarefas paralelas por pessoa |
| Defeito | Retrabalho por falha | Escape de fase; retorno de fase |

## Uso
O flow_check.py mede espera (WIP e idade), defeito (retornos e escapes) e processamento excessivo (portão de tipo trivial). O desperdício mais caro é o defeito que chega tarde; por isso a retroalimentação existe.
