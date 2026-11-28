# Mutação e cobertura com significado

Cobertura diz o que foi executado. Mutação diz se o que foi executado **detecta alteração**. Asserção fraca dá cobertura alta e mutação baixa.

## Cobertura: o que medir
- **Linhas e ramos**, sempre no mesmo relatório. Cobertura só de linhas deixa `if` sem o caminho falso.
- **Regras críticas separadas** (cobertura por área de risco 9, ver `test-scenarios/priorizacao-por-risco.md`). Média esconde a regra que importa.
- **MC/DC** (cobertura de decisão modificada por condição) para código de risco alto com condições compostas, como regra de autorização ou cálculo financeiro: cada condição precisa mudar o resultado em algum teste. Ferramentas: Testwell CTC, LDRA, ou cobertura MC/DC do compilador quando suportada.

## Mutação
1. Gere mutantes nas regras críticas: troca de operador, de constante, remoção de condição, inversão de retorno.
2. Rode os testes contra cada mutante. Mutante morto = algum teste falhou. Sobrevivente = nenhum teste falhou.
3. Para cada sobrevivente, decida por escrito:
   - **matar**: escreva o teste que o detecta;
   - **aceitar**: mutação equivalente (não muda o comportamento), com o motivo;
   - **corrigir teste**: a asserção existe mas não verifica o valor certo.
4. Meta: `mutation_min` no `harness.config.json` (padrão 80% de mutantes mortos nas regras críticas).

## Ferramentas
PIT (Java), Stryker (.NET, JavaScript), mutmut (Python). Para .NET, o Stryker.NET é o caminho com o stack do ValeTransporte.

## Armadilhas
- Mutação em código sem teste mata zero mutantes e não ensina nada: rode só nas regras cobertas.
- Tempo: mutação é cara. Roda no noturno, sobre o conjunto de regras críticas, não em todo commit.
- Equivalente não é desculpa: justifique com o motivo técnico.
