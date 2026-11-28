# Validação de Big O: estática e empírica

Duas camadas, com limites diferentes. Nenhuma substitui a outra.

## Estática (análise do código, sem executar)
O estimador (`scripts/complexidade.py`) lê as linhas do diff com o contexto da função e calcula:
- **Laços aninhados:** cada laço de iteração linear soma um grau à classe; laço com divisão pela metade (halving) soma log.
- **Operações lineares dentro de laço:** busca em lista, `Contains`, `IndexOf`, `in`, `includes` somam um grau.
- **Ordenação dentro de laço:** soma um grau com log.
- **Concatenação de string em laço e consulta por iteração (N+1):** soma um grau.
- **Recursão:** duas chamadas próprias sinalizam O(2^n); uma chamada sinaliza que a profundidade precisa ser medida.

Limites conhecidos (o estimador é heurístico):
- Não sabe o tipo das coleções: `Contains` em conjunto (hash) é O(1), e o estimador assume lista.
- Não analisa funções chamadas: se `f` chama `g` que é O(n²), `f` parece O(1).
- Trabalha com o trecho do diff e o contexto das linhas vizinhas; o custo de código que não está no hunk não aparece.
- Linguagens com sintaxe muito diferente podem não ser reconhecidas pelo cabeçalho da função.

Por isso a estimativa estática é **hipótese para revisão**, não prova. Ela direciona a atenção e aponta o que medir.

## Empírica (medição com tamanhos crescentes)
O `scripts/bigo_empirico.py` ajusta medições `(n, tempo)` aos modelos O(1), O(log n), O(n), O(n log n), O(n²), O(n² log n) e O(n³), por regressão em escala logarítmica: log(t) = log(c) + log(f(n)). O modelo de menor resíduo é o melhor ajuste.

Protocolo de medição:
- **Ambiente de paridade**, com dados de volume realista e sem outros processos pesados.
- **Aquecimento** (descartado) e pelo menos **5 execuções por tamanho**, reportando a mediana.
- **Faixa de n de pelo menos 8 vezes** entre o menor e o maior: abaixo disso, n e n log n são indistinguíveis.
- **Pelo menos 4 tamanhos**, em progressão geométrica (1 mil, 2 mil, 4 mil, 8 mil, 16 mil, por exemplo).
- **Ruído abaixo de 15%** (resíduo logarítmico): acima disso, a medição é refeita, não interpretada.
- **Caso de tempo**: cronometrar só a função, sem I/O externo que não faça parte do custo declarado; registrar o que foi incluído.

Limites da empírica:
- Não separa O(2^n) de polinômio de grau alto com pouca faixa de n: para recursão exponencial, use a estática e um teste com n pequeno.
- Cache, JIT, coleta de lixo e concorrência distorcem o tempo: por isso o aquecimento e a mediana.
- Medição com n pequeno favorece algoritmos de constante alta; a classe só aparece quando n cresce.

## Como as duas camadas se combinam na revisão
1. A estática compara a classe estimada com a declarada no contrato de complexidade e aponta funções sem declaração.
2. A empírica valida a declaração quando há medição. Se a medição contradiz a declaração, o achado é bloqueante em caminho quente.
3. Se a estática e a empírica discordam (por exemplo, a estática vê O(n²) e a medição mostra O(n log n)), a medição vence, mas a discrepância vira pergunta ao autor: a estimativa estática pode ter errado o tipo de uma coleção.
