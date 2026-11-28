# Classificação de falhas e roteamento

Toda falha tem uma classe e um destino. A classe diz o tipo de problema; o destino diz quem corrige. Sem classificação, a falha é opinião.

| Classe | O que é | Sinal típico | Destino |
|---|---|---|---|
| regra | O comportamento do código não corresponde ao cenário | Asserção de valor ou de estado | feature-development |
| setup | O teste não consegue começar (import, compilação, configuração) | ModuleNotFoundError, CS0246, Cannot find module | test-execution (infraestrutura de teste) |
| ambiente | Dependência externa indisponível | Connection refused, timeout de serviço, container parado | Infraestrutura |
| dado | Massa de teste inválida ou ausente | Entidade não encontrada, valor fora do domínio do dado sintético | test-implementation |
| instabilidade | Falha intermitente sem causa estável | Falha em uma execução, sucesso em outra com a mesma seed | test-implementation (com quarentena) |

## Regras de classificação
- **Setup nunca é regra.** Erro de import não prova que a regra está errada. O checador bloqueia essa troca.
- **Regra precisa de evidência de comportamento**: a asserção que falhou e o valor esperado vs obtido.
- **Instabilidade só é classificada depois de reproduzir** (ver `testes-instaveis.md`).
- **Mais de uma classe:** classifique pela causa raiz, não pelo sintoma.

## Formato em `classificacao-falhas.md`
```
| teste | classe | destino | evidência |
|---|---|---|---|
| tests.unitarios.test_regras::test_cancela_pago | regra | feature-development | esperado CANCELADO, obtido PAGO |
```
