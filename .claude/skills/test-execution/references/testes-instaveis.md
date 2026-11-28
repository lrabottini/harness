# Testes instáveis: reproduzir, isolar e decidir

Teste instável falha e passa sem mudança no código. É o tipo de falha mais caro, porque consome a confiança do pipeline.

## Reproduzir
- Rode o teste N vezes com a mesma seed (`repeat_runs.py --runs 5 --seed <n>`).
- Rode com ordem aleatória, com seeds diferentes. Falha que só aparece em certa ordem é dependência entre testes.
- Rode sob carga (outros testes em paralelo) para expor concorrência.

## Causas e sinais
| Causa | Sinal | Próximo passo |
|---|---|---|
| Espera fixa ou tempo real | Falha por timeout, aleatória | Esperar por condição (test-implementation) |
| Ordem ou estado compartilhado | Falha só depois de outro teste | Isolar dados; limpar estado |
| Concorrência | Falha em paralelo, não em série | Sincronizar; reproduzir com carga |
| Rede ou serviço externo | Timeout, conexão recusada | Dublê na fronteira ou container |
| Aleatoriedade sem seed | Valor diferente a cada rodada | Fixar seed e registrar |
| Relógio | Falha perto de virada de dia, hora ou horário de verão | Injetar relógio |

## Decidir: corrigir ou quarentenar
- **Corrigir** quando a causa é conhecida e a correção é pequena.
- **Quarentena** quando a correção exige tempo: ticket obrigatório, dono, prazo de saída (no máximo 14 dias, ver `slo-estabilidade.md`) e registro em `estabilidade.md`.
- **Nunca** use retry automático para ficar verde. Retry esconde a instabilidade e a transforma em atraso.
