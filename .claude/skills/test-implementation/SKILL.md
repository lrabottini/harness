---
name: test-implementation
description: Implementa os testes automatizados (unitários, integração, contrato, e2e, performance, segurança, propriedade) a partir dos cenários aprovados, em TDD com red verificado, usando dublês por fronteira, organização de código de teste, dados sintéticos e padrões de flakiness e smells, verificado por tests_check.py. Use ao transformar CEN em código de teste, ao escrever testes de regressão para um bug, ao caracterizar código legado, ao corrigir teste instável ou quando pedirem "escreve os testes", "TDD", "teste unitário, integrado ou e2e", mocks, fixtures ou contratos.
---
# Implementação de Testes

## Fronteira
Esta skill escreve o **código dos testes** a partir dos cenários da `test-scenarios` (ver `docs/guardrails/agent-boundaries.md`). Não decide o que deve ser provado (test-scenarios), não executa a suíte nem os gates (test-execution), não altera código de produção (feature-development) e não altera cenário nem spec. Se um cenário não é implementável como escrito, abre CR para a test-scenarios.

## Entradas
1. `04-test-scenarios.md` aprovado no G3, com CEN, técnica, nível, prioridade e oráculo.
2. Testes existentes do repositório: framework, convenções, pastas e padrões de massa. Siga o que já existe; framework novo exige ADR.
3. Código de produção, somente para leitura, para saber as interfaces a chamar.

## Ciclo (TDD sobre o cenário)
1. Para cada CEN, escreva a **lista de testes** (uma linha por comportamento). Ver `references/ciclo-red-green.md`.
2. **Red:** implemente o primeiro item. Rode. Ele deve falhar pela asserção da regra, não por erro de setup. A saída vai para `evidence/red.txt` (modelo em `templates/red.txt`).
3. **Green:** o mínimo de produção, decidido pelo dev, nunca pela test-implementation. Se o red exige produção que não existe, o item fica bloqueado até o dev implementar.
4. **Refatorar** com testes verdes.
5. Repita para cada item da lista.

Para aceitação (ATDD), cada CEN P1 vira um teste de aceitação vermelho antes dos testes unitários que o desdobram.

## Casos de segurança (catálogo da security-testing)
Quando a feature tem `evidence/seguranca/catalogo.md`, cada caso SEC-xxx com prioridade P1 é implementado como teste em `tests/seguranca/`, com o mesmo identificador no nome da função (com underscore) ou no comentário (com hífen). O caso verifica a **recusa**: falha quando a proteção não se sustenta. Ver `../security-testing/references/casos-de-abuso-como-codigo.md`. Você escreve o teste; a security-testing decide o que é caso e interpreta o resultado.

## Regras obrigatórias
- **Vínculo:** cada teste carrega `CEN-xxx` no corpo (ou no nome, quando a linguagem permite). Teste sem CEN é bloqueante.
- **Asserção:** todo teste verifica um resultado observável, com valor. Asserção trivial (`assert True`) é bloqueante.
- **Sem captura vazia:** erro esperado é asserido, não engolido.
- **Sem desativação sem ticket:** `skip`, `@Disabled`, `xit` e quarentena exigem ticket na mesma região do teste.
- **Determinismo:** relógio injetado, seed registrada, nenhuma espera fixa (`sleep`). Espera é por condição com tempo limite.
- **Dados sintéticos:** nenhum dado real. CPF e CNPJ inválidos ou com `harness:allow-synthetic`; e-mail só em domínio de teste.
- **Isolamento:** cada teste cria e limpa seus dados; nenhum depende da ordem.
- **Nível na pasta:** o teste fica na pasta do nível do CEN. Unitário não depende de infraestrutura; e2e fica em `tests/e2e`.
- **Dublês por fronteira:** dublê na fronteira externa e no unitário; banco real em container no integração (`references/dublês-por-fronteira.md`). Mais de três dublês no mesmo teste pede revisão.
- Nomes que descrevem regra e resultado. Um comportamento por teste.

## O que implementar por nível
| Nível | Como implementar | Referência |
|---|---|---|
| Unitário | Regra pura, dublês só na fronteira, fakes para repositórios | `dublês-por-fronteira.md` |
| Integração | Container efêmero (Testcontainers), schema migrado, dados próprios | `dublês-por-fronteira.md` |
| Contrato | Expectativa do consumidor, verificação no provedor | `contratos-e-propriedades.md` |
| Propriedade | Gerador com seed, contraexemplo vira teste de regressão | `contratos-e-propriedades.md` |
| E2e | Page objects ou Screenplay, seletores por papel e `data-testid`, traces sem PII | `organizacao-do-codigo-de-teste.md` |
| Performance | Script que aplica a carga do CEN e verifica o oráculo; execução é da test-execution | `execucao-por-nivel.md` |
| Segurança | Casos de abuso: acesso alheio, parâmetro manipulado, token expirado | cenários da test-scenarios |
| Regressão | Reproduz o bug antes da correção; falha antes, passa depois | `ciclo-red-green.md` |
| Caracterização | Congela o comportamento de legado antes da mudança | `legado-caracterizacao.md` |

## Teste de regressão de bug
1. Reproduza o defeito num teste que falha com a saída do bug (red).
2. Corrija pelo dev (feature-development).
3. O teste passa (green). Registre as duas saídas.
4. O teste fica no repositório para sempre, com o identificador do bug.

## Testes instáveis
Teste instável não é corrigido com retry. Diagnostique a causa (`references/flakiness-e-smells.md`), corrija, e se a correção precisar de tempo, coloque em quarentena com ticket, dono e prazo.

## Saída
- Código de teste no repositório, nas pastas do nível.
- `evidence/red.txt` com a saída do red de cada CEN P1 (e dos demais implementados).
- Matriz RF → CEN → TC atualizada em `04-test-scenarios.md` com o caminho do teste.

## Verificação
`python .claude/skills/test-implementation/scripts/tests_check.py --tests tests/ --cenarios docs/specs/<feature>/04-test-scenarios.md --evidence docs/specs/<feature>/evidence/red.txt`

O checador confere: vínculo com CEN; cobertura de cada cenário (P1 bloqueante, demais importante); asserção presente e não trivial; skip e quarentena com ticket; sleep, relógio e aleatoriedade sem controle; captura vazia; dublês em excesso; dublê de banco em integração; dado pessoal; nível x pasta; evidência de red presente, sem erro de setup e com falha para cada CEN implementado.

Ele não executa os testes. A execução, a cobertura e a mutação são da test-execution.

## Portão G4
Só pede aprovação com `tests_check.py` sem bloqueante. Os cenários P2 e P3 sem teste ficam como importante e entram no backlog com dono e prazo.

## Referências e exemplos
| Arquivo | Uso |
|---|---|
| `schema/test-impl-rules.json` | Limites e destinatários do checador |
| `references/ciclo-red-green.md` | Ciclo, red válido e inválido, teste que nasce verde |
| `references/dublês-por-fronteira.md` | Tipos de dublê e regra por nível |
| `references/organizacao-do-codigo-de-teste.md` | Pastas, nomes, AAA, builders, page objects |
| `references/flakiness-e-smells.md` | Causas de instabilidade, quarentena e smells |
| `references/legado-caracterizacao.md` | Testes de caracterização antes de mudar legado |
| `references/execucao-por-nivel.md` | Em qual etapa do pipeline cada nível roda |
| `references/dados-de-teste.md` | Massa sintética, CPF, e-mail e cartão |
| `references/contratos-e-propriedades.md` | Contrato consumidor-driven e testes de propriedade |
| `templates/red.txt` | Modelo da evidência de red |
| `examples/tests/complete/` | Implementação de referência dos 13 cenários P1 (exit 0) |
| `examples/tests/incomplete/` | Caso com falhas plantadas (exit 1) |
| `examples/test-tests-check.sh` | Teste reproduzível do checador, com 13 mutações |

| `references/teste-de-contrato-pact.md` | Contrato orientado ao consumidor (Pact) |
| `references/testes-de-integracao-e-containers.md` | Dependência real em container efêmero |

## Não faz
Decide o que é caso de segurança · decide o que testar · executa a suíte, a cobertura ou a mutação · escreve código de produção além do mínimo do dev · altera cenário, spec ou arquitetura · usa retry para esconder instabilidade · copia dado de produção.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `tests_check.py` aponta teste sem vínculo com CEN | Nome ou comentário sem o identificador | Acrescente o CEN-xxx no nome ou em comentário do teste |
| Evidência red ausente ou com erro de setup | O teste não compila ou importa módulo inexistente | Corrija o setup (import, fixture) até a falha ser de asserção e registre em `evidence/red.txt` |
| Espera fixa (sleep) detectada | Teste dependente de tempo real | Espere por condição com tempo limite; injete o relógio quando houver data |
| Teste desativado sem ticket | skip ou quarentena sem dono | Vincule a um ticket com prazo, ou reative o teste |
| Dublê de banco em teste de integração | O dublê esconde dialeto e isolamento | Use a dependência real em container efêmero (`references/testes-de-integracao-e-containers.md`) |

## Retroalimentação
Antes de executar, leia as ações abertas em que esta skill é alvo (`docs/retro/acoes/`, campo `skill_alvo`) e aplique as que se aplicam. Toda falha que esta fase deveria ter pego vira FAL com ACAO nesta skill. Cada ação implementada exige teste de regressão e entrada em `CHANGELOG.md` desta pasta. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.
