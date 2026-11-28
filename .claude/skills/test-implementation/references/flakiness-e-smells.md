# Flakiness e test smells

## Flakiness (teste que passa e falha sem mudança no código)
| Causa | Sinal | Correção |
|---|---|---|
| Espera fixa | `sleep`, `setTimeout` | Esperar por condição com tempo limite |
| Relógio real | `now()`, data do dia | Injetar relógio e fixar a data do cenário |
| Aleatoriedade sem seed | `random`, `uuid`, `Guid.NewGuid` | Fixar seed e registrar |
| Ordem entre testes | Falha só quando roda junto | Isolar dados; nenhum teste depende de outro |
| Estado compartilhado | Fixture global mutável | Dados por teste; limpeza garantida |
| Concorrência | Falha intermitente em paralelo | Sincronizar explicitamente; repetir para reproduzir |
| Rede e serviço externo | Timeout esporádico | Dublê na fronteira externa; integração com container |
| Ambiente | Passa na máquina, falha no CI | Versões fixadas; container para dependências |

**Política de quarentena:** teste instável é colocado em quarentena só com ticket, dono e prazo. Quarentena é marcada no código (`@flaky` com ticket). O tests_check.py bloqueia quarentena sem ticket. Quarentena acima de 14 dias vira falha do pipeline (decisão do test lead).

## Test smells (Van Deursen e Moonen)
| Smell | Sinal | Impacto |
|---|---|---|
| Teste sem asserção | Nenhum `assert`/`expect` | Passa com qualquer código |
| Asserção trivial | `assert True` | Nunca falha |
| Captura vazia | `except: pass` | Esconde a falha |
| Teste desativado | `skip`, `@Disabled` sem ticket | Morre sem aviso |
| Teste longo | Dezenas de linhas com várias razões para falhar | Diagnóstico difícil |
| Teste dependente de ordem | Compartilha estado | Flakiness |
| Mistério | Dados que o leitor não entende | Manutenção cara |
| Mock excessivo | Muitos dublês no mesmo teste | Acoplamento à implementação |
| Teste gerador de ruído | Log inútil em todo teste | Falha real some no meio do ruído |
| Duplicação | Mesmo setup em dez testes | Mudança exige dez edições |
| Dado real | E-mail, CPF de pessoa | Violação de LGPD |

Diagnóstico: o tests_check.py detecta a maioria dos smells estáticos. O restante é revisado no code review.
