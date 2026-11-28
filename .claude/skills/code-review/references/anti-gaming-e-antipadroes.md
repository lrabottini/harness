# Anti-gaming e antipadrões

## Anti-gaming: a mudança que faz o gate passar sem melhorar nada
| Sinal | Por que é grave | Como o checador pega |
|---|---|---|
| Limite de cobertura reduzido | O gate deixa de proteger | Diff de configuração com número menor |
| Teste desativado (skip, xit, @Disabled) | Teste que nunca roda | Diff com marcador sem ticket |
| Asserção removida ou enfraquecida | Teste passa sem provar | Contagem de asserções no diff de teste |
| Supressão de aviso (eslint-disable, noqa, NOSONAR, nosec) | Analisador calado | Padrão no código de produção |
| Gate removido ou comentado no CI | Verificação sumiu | Diff em .github e scripts do gate |
| Captura de erro vazia | Falha escondida | Padrão (também pelo dev_check) |
| Número mágico que o teste copia | Teste que acompanha o bug | Número em asserção, reportado como nit |

Anti-gaming é bloqueador: a revisão reprova e o caso vai para a retroalimentação.

## Antipadrões de código que a revisão procura
- **Deus-classe e função longa:** muitas responsabilidades. Sinal: bloco contínuo grande, muitos parâmetros.
- **Inveja de dados:** função que usa mais dados de outro objeto do que os próprios.
- **Primitive obsession:** dinheiro, CPF e status como string ou int solto.
- **Flag arguments:** parâmetro booleano que muda o comportamento da função.
- **Código morto e comentado:** removido, não guardado em comentário.
- **Duplicação com pequenas diferenças:** a diferença é a regra que alguém esqueceu.
- **Consulta em laço (N+1):** o banco responde uma vez por item.
- **Bloqueio assíncrono (.Result, .Wait()):** risco de deadlock.
- **async void:** exceção que não pode ser capturada pelo chamador.
- **Espera fixa:** timing que quebra em outra máquina.
- **Concatenação em SQL, comando ou HTML:** injeção (confirmação com security-testing).
- **Log com dado pessoal ou sem estrutura:** privacidade e operação.

Referências: Martin Fowler (*Refactoring*, catálogo de code smells), Robert C. Martin (*Clean Code*).
