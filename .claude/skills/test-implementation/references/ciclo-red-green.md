# Ciclo red-green-refactor e verificação do red

## Ciclo
1. **Lista de testes.** A partir do CEN, escreva a lista de comportamentos a provar (uma linha por item). Não escreva o código ainda.
2. **Red.** Escreva um teste da lista. Rode. Ele deve falhar **pelo motivo esperado**: a asserção do comportamento, com a mensagem prevista.
3. **Green.** Escreva o mínimo de código de produção para o teste passar. Nada além da lista.
4. **Refatorar.** Com tudo verde, melhore nomes, duplicação e estrutura. Os testes são a rede de segurança.
5. Volte ao item 2 com o próximo item da lista.

## Red válido e red inválido
| Válido | Inválido |
|---|---|
| `AssertionError: esperado CANCELADO, obtido PAGO` | `ModuleNotFoundError: No module named 'pedidos'` |
| `expected 409 received 200` | `SyntaxError` ou erro de compilação |
| Falha na asserção que descreve a regra | Falha na fixture, na configuração ou no banco |
| Falha que some quando a regra é implementada | Falha que continuaria mesmo com o código certo |

O tests_check.py rejeita a evidência de red que contém erro de setup. O teste de red válido só existe quando a falha é consequência da ausência da regra.

## Teste que nasce verde
Teste que passa antes do código existir não prova nada. Antes de aceitar, confira uma destas causas: o comportamento já existia (então o teste é de regressão e deve ser rotulado como tal); o teste não verifica nada; ou a asserção é trivial. Para tirar a dúvida, mutar o código de propósito e ver se o teste falha.

## Regra de ouro do TDD aqui
Nenhum código de produção sem um teste vermelho que o exija. Exceção: refatoração com testes verdes existentes, ou teste de caracterização (ver `legado-caracterizacao.md`).

## Registro
A evidência do red (`evidence/red.txt`) é a saída da execução com o CEN em cada linha de falha. Modelo em `templates/red.txt`.
