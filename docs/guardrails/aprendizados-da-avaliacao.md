# Aprendizados da avaliação dos verificadores

Durante a implementação e os testes das skills, os verificadores tiveram defeitos reais. Cada defeito virou falha de retroalimentação (FAL) com ação (ACAO) na skill de origem, ou ficou registrado como padrão obrigatório para os novos verificadores. Este documento é a lista de padrões.

## Padrões obrigatórios para todo verificador
1. **Ler todas as ocorrências.** Um título repetido em um documento não pode esconder conteúdo. Leitura de seção concatena todas as ocorrências. (ACAO-001 a ACAO-006)
2. **Validar a mutação antes de confiar no resultado.** Um teste de mutação que não altera o arquivo alvo passa como falha do verificador. Antes de rodar o checador, confirme que o arquivo mudou.
3. **Testar com fixture copiada.** Cada caso de teste roda numa cópia do exemplo. Mutações acumuladas entre casos produzem resultado enganoso.
4. **Caminhos relativos ao contrato.** Um caminho de medição, de evidência ou de patch é resolvido a partir da pasta da feature, e não da raiz do projeto. Arquivo no lugar errado é reprovação honesta, não bug de validação.
5. **Validar o contrato inteiro, não só o que foi tocado.** Uma declaração ilegível ou um limite reduzido é reprovado mesmo que a função não tenha sido alterada.
6. **Tolerar flexões de linguagem.** Afirmações de sucesso aparecem no singular e no plural ("passou", "passaram"); padrões de afirmação cobrem as formas.
7. **Combinar código de saída com evidência.** Código zero de um comando não prova sucesso. Uma execução é verde só se o código é zero e o relatório não tem falha.
8. **IDs por prefixo explícito.** Derivar identificadores das primeiras letras de um tipo gera colisão (SEC-AUT para autorização e autenticação).
9. **Regras por tipo de controle.** Uma ameaça de cadeia de suprimentos não é verificada por um caso de recusa. O tipo do controle decide o que é prova.
10. **Regras multilinha.** Captura vazia com `except` e `pass` em linhas separadas, e `catch {}` em duas linhas, são detectados por janela de linhas.
11. **Expressões regulares de valor com escape.** Substituição por regex interpreta barras invertidas; use função de substituição quando o texto novo tem escapes.
12. **Tabelas e campos com acento.** Cabeçalhos normalizados sem acento; valores com e sem acento comparados igualmente.
13. **Identificadores de requisito e cenário não são tickets.** Um padrão de ticket exclui CEN, RF, OP, MSG, RNF, QAS, FF, DA e BUG.
14. **Mensagem de erro com o texto que o teste espera.** O teste de regressão compara o texto real do verificador; mudar a mensagem exige mudar o teste na mesma alteração.

## Padrões de processo
- **Ler o estado publicado antes de editar.** Uma edição do portal feita de memória falhou por texto diferente do publicado. Leia com a ação de leitura do artefato antes de montar as substituições.
- **Verificar o arquivo gravado.** Uma substituição por regex quebrou a sintaxe de um verificador. Compile o arquivo antes de gravar e rode a bateria da skill em seguida.
- **Não confiar na baseline.** Quando a bateria de regressão cai, o primeiro passo é restaurar o arquivo a partir do último pacote íntegro, não remendar.

## Onde cada padrão foi aplicado
| Padrão | Skill | Registro |
|---|---|---|
| 1 seções repetidas | requirements-analysis, spec-writing, test-scenarios, solution-architecture, security-testing, lgpd-privacy-review | FAL-001 a FAL-006, ACAO-001 a ACAO-006 |
| 2 mutação válida | test-scenarios, test-implementation | CHANGELOG (aprendizado) |
| 3 fixture copiada | lgpd-privacy-review, code-review, security-testing | CHANGELOG |
| 4 caminho relativo ao contrato | lgpd-privacy-review, code-review | CHANGELOG |
| 5 contrato inteiro | code-review | CHANGELOG |
| 6 flexão | test-execution | CHANGELOG |
| 7 código e evidência | test-execution | CHANGELOG |
| 8 IDs por prefixo | security-testing | CHANGELOG |
| 9 regra por tipo | security-testing | CHANGELOG |
| 10 regras multilinha | feature-development | CHANGELOG |
| 11 escape em regex | solution-architecture, todas as edições | CHANGELOG |
| 12 acentos | spec-writing, test-scenarios | CHANGELOG |
| 13 identificadores que não são ticket | test-implementation | CHANGELOG |
| 14 mensagem esperada | code-review, test-execution | CHANGELOG |
