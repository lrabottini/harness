# Fronteiras entre agentes

**Regra 1:** cada artefato tem exatamente um dono (**R**). Quem consulta fica como **C** (consultado). Quem só recebe fica como **I** (informado).
**Regra 2:** nenhum agente altera artefato de outro dono. Quando precisa de mudança, abre um **Change Request (CR)** para o dono.
**Regra 3:** artefato aprovado num portão (G1, G2…) é insumo imutável para as fases seguintes. Alterá-lo exige CR e reaprovação do portão afetado.

## Matriz de artefatos

| Artefato | R (dono) | C (consultados) | Lê como entrada | Não decide |
|---|---|---|---|---|
| `03-stack-context.md` (inventário do projeto) | solution-architecture | requirements-analysis (I) | repositório, somente metadados | regra de negócio, requisito |
| `01-requirements.md` | requirements-analysis | PO, DPO, arquitetura | fontes (código, ITSM, vídeo, voz, documentos) | tecnologia, arquitetura, formato |
| `02-spec.md` | spec-writing | PO, arquitetura, segurança, DPO | 01 confirmado | tecnologia, banco, protocolo, formato de arquivo de contrato, performance |
| `03-architecture.md` e ADRs | solution-architecture | spec-writing, security-testing, lgpd-privacy-review | 01 (RNF), 02, 03-stack-context | regra de negócio, critérios de aceite, cenários |
| `04-test-scenarios.md` | test-scenarios | QA, spec-writing, solution-architecture | 02, 03 | código, tecnologia |
| Código de teste (unit, integração, e2e) | test-implementation | test-scenarios | 04 | código de produção |
| Código de produção, migrações | feature-development | solution-architecture, spec-writing | 02, 03, testes | spec, arquitetura, asserção de teste |
| `evidence/` (execução) | test-execution | feature-development | testes e gates | correção de código |
| `05-security.md` | security-testing (+ security-auditor) | solution-architecture | 02, 03, código | correção (roteia para dono do código) |
| `06-lgpd.md` | lgpd-privacy-review (+ privacy-auditor) | spec-writing (classes), DPO | 01, 02, 03 | base legal final (DPO) |
| Veredito de review | code-review (+ code-reviewer) | security-testing, lgpd-privacy-review | diff, 02, 03, 04 | edição de código |
| Docs de produto e técnica | product-technical-docs | todos | artefatos aprovados | comportamento, contrato |
| `STATUS.md`, fases, portões | sdlc-flow | todos | estado dos artefatos | conteúdo de domínio |

## Temas disputados e o dono de cada um

| Tema | Dono | Participação | Regra |
|---|---|---|---|
| Escolha de tecnologia e componentes | solution-architecture | spec-writing não nomeia tecnologia | Spec só cita tecnologia quando é restrição (RC) com origem |
| Adequação da stack às metas de RNF | solution-architecture | requirements define a meta numérica | Arquitetura lê o inventário do projeto e avalia cada RNF |
| Otimizar ou trocar componente | solution-architecture | security-testing (impacto), DPO (dado) | Otimizar é o padrão. Trocar exige gargalo medido, prova reproduzível, custo, migração e ADR |
| Formato do contrato (OpenAPI, .proto, SDL, AsyncAPI, etc.) | solution-architecture | spec-writing valida o conteúdo | Arquitetura escolhe o formato e produz o artefato. Spec define o modelo canônico |
| Modelo canônico das operações e mensagens | spec-writing | solution-architecture confere se é implementável | Spec descreve o que o contrato promete, sem formato |
| Metas de RNF | requirements-analysis | spec-writing transforma em SLI/SLO | Requisitos define o alvo. Spec define a medição. Arquitetura define o desenho. Test-execution mede |
| Cenários de performance e carga | test-scenarios | solution-architecture define o ambiente | Cenário nasce do SLO. Execução é de test-execution |
| Classificação de dado pessoal por campo | spec-writing propõe | lgpd-privacy-review valida; solution-architecture aplica controles | Dono da validação de privacidade é lgpd-privacy-review |
| Fronteiras de confiança e threat model | security-testing faz as ameaças | solution-architecture fornece as fronteiras | Achados são de security-testing. Correção é do dono do código |
| Autorização (papel × ação) | spec-writing define | solution-architecture implementa o mecanismo; security-testing testa abuso | Três donos, uma fase cada |
| Decisão deixada à arquitetura (DA-xxx) | spec-writing abre | solution-architecture resolve | `check_handoff.py` confere que todas foram decididas |
| Dependência nova | solution-architecture decide | security-testing verifica licença e CVE | Humano aprova |
| Migrações de esquema | solution-architecture desenha | spec-writing define o modelo lógico; feature-development escreve | Migração reversível é exigência da arquitetura |
| Testes de propriedade e mutação | test-scenarios define a propriedade e as regras que entram na mutação | test-implementation escreve; test-execution roda a mutação | Critério é de test-scenarios; execução é de test-execution |
| Fitness functions (regra arquitetural em teste) | solution-architecture define a regra | test-implementation escreve o teste em tests/architecture/ | Regra é da arquitetura; código do teste é da implementação |
| Premissa ou desenho refutado durante a implementação | feature-development abre AR com a evidência e pausa a fatia afetada | solution-architecture decide, atualiza 03 e ADRs, e reaprova o trecho no G2 | Quem implementa questiona; quem decide é a arquitetura |
| Evidência de execução e classificação de falha | test-execution executa, classifica e roteia | dono da correção (feature-development, test-implementation ou infraestrutura) | Quem executa não decide a causa sozinho; a classe é conferida pelo execution_check.py |
| Vulnerabilidade e caso de abuso | security-testing define o catálogo SEC-xxx, executa as ferramentas, triagem e envia cada VULN ao dono | test-implementation escreve o teste de abuso; test-execution roda; dono da correção corrige | Quem define e interpreta é security-testing; quem escreve o teste é test-implementation; quem corrige é o dono |
| Controle de privacidade (inventário, cópias, retenção, direitos) | lgpd-privacy-review valida controles e testes | DPO decide base e RIPD; jurídico decide interpretação; spec-writing propõe a classe de dado | Quem decide a base e o RIPD é o DPO; a skill exige a decisão registrada |
| Incidente de produção e postmortem | incident-response é a única dona do registro (INC), do postmortem e das métricas | DPO decide a comunicação à ANPD; security-testing registra a VULN; feature-development corrige o código; code-review faz a revisão posterior; a fase de origem recebe a FAL | O agente não opera produção; severidade e comunicação são decisões humanas registradas |
| Veredito de revisão de código | code-review revisa, pré-triaga o diff e emite o veredito com achados rotulados e origem | autor corrige; fase de origem revisa a regra quando há escape | Revisor não edita código e não é o autor; veredito é coerente com os achados |
| Fluxo, portões e decisões do processo | sdlc-flow conduz a ordem, registra decisões, riscos, retornos e fechamento; flow_check.py confere a feature | cada skill é dona do conteúdo da própria fase; aprovadores humanos decidem os portões G1, G2 e G7 | O agente não aprova portão humano, não pula portão e não decide o conteúdo de outra fase |
| Documentação publicada | product-technical-docs escreve e verifica o texto contra o código real | feature-development é dono do código e do contrato; PO valida o resumo e SRE valida o runbook | A documentação não inventa comportamento, e não altera contrato para acompanhar o texto |
| Atrito do próprio harness (papercut) | harness-feedback registra com número reservado e tria | dono da skill corrige por PR; o dono do harness promove a FAL com ACAO | O agente registra o atrito e segue; não corrige a skill, o verificador nem o guard por conta própria |
| Teste que falha | test-execution classifica a causa | código → feature-development; teste com asserção errada → test-implementation via CR; infraestrutura de teste → test-execution | Ninguém enfraquece asserção para passar |
| Mudança de comportamento na implementação | feature-development abre CR | spec-writing atualiza; G1 é reaprovado se o comportamento mudar | Código que diverge da spec sem CR é bloqueado no review |
| Documentação de API | product-technical-docs | solution-architecture (contrato aprovado) | Docs derivam do artefato aprovado. Não criam contrato |

## Lacunas verificadas

Todo tema da matriz de artefatos tem exatamente um R. Os temas disputados acima foram conferidos contra as skills: cada decisão tem um dono com a fase correspondente. Quando uma skill nova for criada, o R dela entra nesta tabela antes de ser usada.

## Change Request (CR)

Arquivo `docs/specs/<feature>/changes/CR-NNN.md`, com estes campos: artefato alvo, dono, quem pede, motivo, impacto em outros artefatos, decisão do dono (aceito, recusado, aceito com ressalva), data e aprovador humano quando o portão exigir.
