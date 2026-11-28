# Dublês por fronteira (test doubles)

Dublê substitui uma dependência para isolar o teste. Escolha pelo nível do teste, não pelo hábito.

## Tipos (Meszaros, xUnit Test Patterns)
| Tipo | O que faz | Quando usar |
|---|---|---|
| Dummy | Preenche parâmetro que não é usado | Assinatura obrigatória sem efeito no teste |
| Stub | Devolve resposta pré-definida | Simular retorno de dependência (cotação, status) |
| Spy | Registra chamadas para consulta depois | Verificar que um efeito externo ocorreu (e-mail enviado, mensagem publicada) |
| Mock | Verifica chamadas esperadas (falha se não ocorrerem) | Interação é o comportamento (notificar exatamente uma vez) |
| Fake | Implementação simplificada e funcional | Repositório em memória para testes de regra |

## Regra por nível
| Nível | Dependência externa | Dependência interna |
|---|---|---|
| Unitário | Dublê (stub, fake ou mock) | Real, se for barata e determinística |
| Integração | Real, em container efêmero (Testcontainers) ou fake documentado | Real |
| Contrato | Dublê do provedor (consumidor) ou real (provedor) | Real |
| E2e | Real ou ambiente de homologação com dados sintéticos | Real |

## Armadilhas
- **Mock excessivo:** mais de três dublês num teste indica que o teste faz demais ou que o design tem dependências demais. O tests_check.py sinaliza.
- **Mock do próprio objeto sob teste:** o teste passa a verificar a implementação, não o comportamento.
- **Dublê de banco em teste de integração:** o teste prova o dublê. Use o banco real em container.
- **Stub que nunca falha:** resposta que sempre é a mesma não exercita o caminho de erro. Pelo menos um cenário deve devolver erro.
- **Mock de biblioteca de terceiros sem contrato:** quando a API muda, o teste continua verde. Use contrato ou teste de integração do adaptador.

## Asserção sobre dublê
Prefira asserção sobre o estado observável (saldo, status, mensagem na fila). Use verificação de chamada (mock) só quando a chamada é o comportamento.
