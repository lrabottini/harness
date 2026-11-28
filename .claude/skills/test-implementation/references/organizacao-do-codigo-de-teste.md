# Organização do código de teste

## Estrutura
Espelhe o nível do cenário nas pastas: `tests/unitarios`, `tests/integracao`, `tests/contrato`, `tests/e2e`, `tests/performance`, `tests/seguranca`, `tests/architecture`. O tests_check.py confere que o nível do cenário bate com a pasta.

## Nome
- Arquivo: `test_<área>_<comportamento>.py` (ou convenção do repositório).
- Função: descreve regra e resultado: `test_cancela_pedido_pago_e_devolve_estoque`.
- Vínculo: `# CEN-xxx` no corpo do teste, ou o identificador no nome quando a linguagem permite. Sem vínculo o teste é bloqueante.

## Estrutura do teste (AAA)
Arrange (montar), Act (executar uma ação), Assert (verificar um resultado). Uma ação por teste. Asserções agrupadas no fim.

## Builders e factories
Massa de teste em funções que criam objetos com valores padrão e sobrescrevem só o necessário:
```python
pedido = pedido_pago(numero="P-100", itens=[("X-1", 2)])   # valores padrão no builder
```
Evita repetir objetos grandes em cada teste e deixa claro o que é relevante.

## Fixtures e setup compartilhado
- Setup compartilhado só para o que é caro e idêntico (container, conexão).
- Dados de teste não compartilhados entre testes: cada teste cria e limpa os seus.
- Fixture global com estado mutável é a origem de testes que passam sozinhos e falham juntos.

## Page objects e Screenplay (e2e)
Encapsule seletores e ações de tela em objetos de página ou atores (Screenplay). O teste fala em negócio ("cancela o pedido"), e a página sabe onde fica o botão. Seletores por papel e `data-testid`, nunca por posição ou texto que muda.

## Helpers e duplicação
Repetição de três ou mais linhas em vários testes vira helper nomeado. Helper não contém asserção: a asserção fica no teste, onde o leitor a vê.

## Dados sintéticos
Massa vem de factories, nunca de cópia de produção. CPF e CNPJ inválidos ou marcados com `harness:allow-synthetic`. Veja `dados-de-teste.md`.
