# Spec-driven development (SDD) e Kiro

Spec-driven development trata a **especificação como fonte da verdade**: ela é escrita antes do código, fica versionada no repositório e é o que o agente (e as pessoas) consultam durante a implementação, em vez de a intenção morar numa conversa. Este harness já é spec-driven por construção. Esta página mostra o que a prática pede, onde o harness a aplica e onde ele ainda não cobre.

## O que as duas referências principais propõem
**Kiro (AWS).** Cada spec são três arquivos em `.kiro/specs/<feature>/`: `requirements.md` (histórias de usuário com critérios de aceite em EARS, no molde "WHEN … THE SYSTEM SHALL …"), `design.md` (arquitetura, interfaces, modelos de dados) e `tasks.md` (plano de implementação numerado). No fluxo completo, cada fase exige aprovação antes da seguinte. Há ainda o *Quick Spec* (as três fases numa passada, sem aprovações, para trabalho pequeno e bem entendido), os fluxos *Requirements-First* e *Design-First*, o *Bugfix Spec* (arquivo `bugfix.md` com comportamento atual, esperado e que deve permanecer), a *Analyze Requirements* (acha inconsistências, ambiguidades e lacunas antes do design), arquivos de *steering* e *hooks*, e execução de tarefas independentes em paralelo, por ondas de dependência. A documentação orienta dividir features grandes em várias specs.

**GitHub Spec Kit.** Fluxo `constitution → specify → clarify → plan → tasks → implement`, com a spec em Markdown versionado. A *constitution* reúne princípios do projeto, e a orientação é torná-los aplicáveis por revisão, evitando regras vagas.

## Mapa entre as três abordagens
| Kiro | Spec Kit | Harness |
|---|---|---|
| `requirements.md` | `spec.md` | `01-requirements.md` (G0) e `02-spec.md` (G1) |
| `design.md` | `plan.md` | `03-architecture.md` (G2) |
| `tasks.md` | `tasks.md` | Plano de fatias do 03 e ciclo por fatia (`feature-development`), com cenários no 04 |
| steering | constitution | `CLAUDE.md`, `docs/guardrails/` e os schemas de cada verificador |
| hooks | (comandos do agente) | O guard e os verificadores de cada portão |
| Analyze Requirements | `clarify` | `gap_check.py`, que gera as perguntas por destinatário |
| Bugfix Spec | (fluxo completo) | Seção **Análise de bug** do 01 |
| Quick Spec | (fluxo completo) | Fluxo reduzido por tipo no `sdlc-flow` (trivial, bug, refatoração) |

## Melhores práticas aplicadas
1. **Spec é a fonte da verdade e é viva.** Mudança de comportamento entra pela spec (CR), nunca só pelo código. O `dev_check.py` bloqueia CR aberto e diff fora do escopo.
2. **Requisito funcional em EARS.** `gap_check.py` pede o molde (`Quando…, o sistema deve…`; `Enquanto…`; `Se…, então…`; `Onde…`; ou `O sistema deve…`). EARS separa gatilho de resposta e vira critério de aceite sem reinterpretação.
3. **Dois níveis de precisão.** A descrição em EARS diz *o que*; o critério em Dado/Quando/Então traz o exemplo com valores e vira cenário de teste.
4. **Uma spec por capacidade.** Acima de 25 RF, `gap_check.py` sugere dividir. Spec grande é difícil de revisar e de aprovar por partes.
5. **Bug com três comportamentos.** Quando a demanda é um defeito, a seção `## Análise de bug` exige comportamento atual, esperado e que deve permanecer. O terceiro é o guarda de regressão; sem ele corrige-se o sintoma e quebra-se outra coisa.
6. **Esclareça antes de projetar.** As perguntas bloqueantes do `gap_check.py` saem antes de qualquer especificação ou desenho.
7. **Aprovação por fase.** G0, G1 e G2, com verificador antes e aprovador humano de papel real.
8. **Tarefas pequenas e verificáveis.** Cada fatia cabe num PR, tem teste e passa pelo `dev_check.py`.
9. **Princípios verificáveis.** Regra do harness só existe se algum verificador a confere.

## Armadilhas conhecidas e a mitigação
| Armadilha | Mitigação no harness | Limite |
|---|---|---|
| Deriva: o código muda e a spec não | CR, escopo declarado, `docs_check.py`, revisão | Não há verificação semântica entre spec e código |
| Cerimônia demais em mudança pequena | Fluxo reduzido por tipo; use requisito único em EARS com critério | Cabe ao `sdlc-flow` classificar bem |
| Spec gerada por IA e aprovada sem leitura | G0 humano; confiança `hipotese` não passa como Must | O verificador não mede o cuidado da leitura |
| Bug tratado com o ciclo completo | Análise de bug leve, só com os três comportamentos | — |

## Usando o harness em times que usam Kiro
O harness não depende do Kiro e **não gera nem lê `.kiro/`**. Se o time usa Kiro, a correspondência é: `01` para `requirements.md` (em EARS), `02` e `03` para `design.md`, e o plano de fatias para `tasks.md`. Os portões e verificadores continuam valendo, porque o Kiro não os substitui. Essa correspondência não foi testada contra uma instalação do Kiro; confirme o formato na documentação atual antes de espelhar arquivos. O Kiro também cita verificação de corretude com testes baseados em propriedades; no harness isso é papel de `test-scenarios` (propriedades), e a disponibilidade no Kiro varia.

## Fontes
Documentação do Kiro sobre specs (kiro.dev/docs/specs); GitHub Spec Kit; Alistair Mavin et al., "Easy Approach to Requirements Syntax (EARS)", 2009. Os produtos mudam rápido: reconfira antes de depender de um detalhe.
