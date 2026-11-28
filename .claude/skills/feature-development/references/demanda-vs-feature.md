# Demanda vs feature: quando o código pode ser escrito

## Estados
| Estado | Onde fica | O que pode |
|---|---|---|
| Demanda | `docs/demandas/<nome>/` | Análise de requisitos, inventário, proposta preliminar. **Sem código.** |
| Feature | `docs/specs/<ticket>-<slug>/` | Especificação e arquitetura aprovadas; implementação permitida |

## Promoção de demanda para feature
1. A análise de requisitos (G0) está aprovada por pessoa.
2. Alguém decide que a demanda vira feature e atribui um ticket.
3. A pasta é movida para `docs/specs/<ticket>-<slug>/`, sem reescrita do conteúdo, e os arquivos ganham os nomes padrão (`01-requirements.md`, `02-spec.md`, `03-architecture.md`).
4. Especificação (G1) e arquitetura (G2) são aprovadas.
5. Só então a implementação começa, em branch `feat/<ticket>-<slug>`.

## O que a implementação faz sem feature
Nada. O `dev_check.py` bloqueia a mudança se não houver `STATUS.md` com G0, G1 e G2 aprovados. Se você precisa de uma prova de conceito para decidir, ela vai numa branch descartável, fora do repositório principal, e não é mergeada.

## Por que importa
Código escrito antes da aprovação cria fato consumado: a equipe passa a defender o código em vez da decisão. A análise de demanda é barata; o código não.
