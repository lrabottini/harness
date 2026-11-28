# Adaptadores por origem

Todos os adaptadores terminam no mesmo ponto: afirmações atômicas com âncora → blocos de requisito no formato padrão.

## Âncoras de evidência

| Tipo | Formato da âncora | Exemplo |
|---|---|---|
| codigo | `caminho:linha` (+ commit curto) | `src/orders/cancel.ts:42 (a1b2c3d)` |
| itsm | `ID#campo` ou `ID#comentário-n` | `PAG-231#c4` |
| video, voz | `hh:mm:ss–hh:mm:ss` + papel do falante | `00:12:31–00:13:05 (Operações)` |
| documento | `arquivo#seção` + versão/data | `prd-pagamentos.md#3.2 (v4)` |
| conversa | `canal/link#mensagem` + data | `chat-ops#msg-1182 (2026-11-20)` |
| resposta | `SRC-n` da resposta + respondente (papel) + data | `SRC-05 (Gerente de Operações, 2026-11-28)` |

## Natureza de cada afirmação

| Natureza | Vira |
|---|---|
| Necessidade, regra, restrição, decisão | Requisito (RF, RN, RC, ou RNF se for qualidade) |
| Comportamento atual (do código) | Requisito `inferido`, com pergunta “intencional ou defeito?” |
| Opinião, hedge (“acho que”, “talvez”) | Hipótese ou pergunta |
| Pergunta em aberto | Pergunta no entregável |
| Ação (dono, prazo) | Fora do requisito; registrar em riscos e dependências |

Pseudonimize na hora: nada de nome, CPF, e-mail ou telefone no entregável, nem em `evidence/req-atoms.md`.

---

## 1. Análise de código (`codigo`)

**O que ler, nesta ordem de valor como evidência de intenção:** testes existentes (dizem o que o time espera), ADRs e docs, mensagens de commit e histórico (`git log -S`, `git blame`), contratos (OpenAPI, schemas), validações e regras no domínio, máquinas de estado, migrações, feature flags e configs, mensagens de erro, jobs e integrações, `TODO`/comentários.

**Como extrair:**
1. Localize o ponto de entrada da funcionalidade (rota, handler, job, evento).
2. Siga o fluxo e liste cada decisão: `if`/`switch`, validação, exceção, estado final, efeito colateral (banco, fila, e-mail).
3. Converta cada decisão em afirmação com âncora `arquivo:linha`.
4. Cruze com os testes: teste passando que cobre a regra aumenta a confiança; ausência de teste é uma lacuna a anotar.

**Armadilhas:** o código mostra o comportamento, não a intenção; flag desligada, código morto, regras duplicadas e divergentes, comportamento acidental (ordem, fuso horário, arredondamento), segredos e PII em fixtures e logs.

**Confiança padrão:** `inferido`. Regra de negócio extraída de código sempre gera a pergunta “intencional ou defeito?”. Quando a demanda é uma mudança, registre os dois lados: estado atual (do código) e estado desejado (do pedido).

## 2. Tickets de ITSM (`itsm`)

Jira, ServiceNow, Zendesk, Freshservice, GLPI, Azure DevOps e similares.

**Classifique primeiro o tipo do ticket:**

| Tipo | Como tratar |
|---|---|
| Incidente | Restaurar serviço vira requisito de correção; investigue a causa raiz e se há problema relacionado |
| Requisição de serviço | Normalmente é uma necessidade nova, verifique catálogo e SLA |
| Mudança (RFC) | Confira aprovação, janela, impacto e plano de rollback; aprovações são evidência de decisão |
| Problema | Agrupa incidentes; a causa raiz é a fonte do requisito |

**O que ler:** título, descrição, campos estruturados (categoria, impacto, urgência, SLA, serviço ou item de configuração afetado), **todos** os comentários (a decisão costuma estar no meio do fio), anexos, tickets vinculados e duplicados, resolução e notas de fechamento (mostram o que de fato funcionou), reaberturas.

**Armadilhas:** o solicitante descreve uma solução, não a necessidade; “urgente” sem impacto declarado; campos com valor padrão; comentários que se contradizem; resolução por contorno (workaround); texto colado de e-mail com assinatura e dados pessoais; capturas de tela com PII.

**Volume como evidência:** muitos tickets parecidos indicam frequência e ajudam a priorizar, mas não criam requisito sozinhos.

**Confiança padrão:** `inferido`. Decisão registrada por aprovador identificado vira `confirmado`.

## 3. Vídeo e voz (`video`, `voz`)

**O que o agente consegue:** trabalhar a partir de **transcrição em texto** com marcação de tempo e falante (VTT, SRT, TXT ou JSON). Se só houver o arquivo de áudio ou vídeo, peça a transcrição (Teams, Meet, Zoom ou ferramenta aprovada). Voz e imagem são dados pessoais: não envie gravação a serviço externo sem aprovação do DPO e sem o aviso de gravação aos participantes.

**Processo:**
1. Mapeie cada participante a um papel: decisor, especialista, usuário, ouvinte.
2. Segmente a transcrição por tópico.
3. Extraia: decisões (“ficou combinado”, “vamos fazer”), requisitos, regras com números, restrições, riscos, perguntas em aberto, ações (dono e prazo) e discordâncias.
4. Separe fato de opinião pelos marcadores de dúvida (“acho que”, “talvez”, “a gente vê depois”, “mais ou menos”).
5. **Todo número, data, sigla, valor e negação ouvido vira pergunta de confirmação escrita.** A transcrição automática erra justamente nesses pontos.
6. Contexto visual perdido (tela compartilhada, quadro): peça o material mostrado.
7. Falas sobrepostas ou trechos inaudíveis têm confiança baixa: registre como pergunta.
8. Reunião não é aprovação: só vira `confirmado` com ata ou resposta escrita de quem decide, sem objeção dos demais.

**Armadilhas:** dado pessoal falado (nomes de clientes, CPF ditado) não vai para o entregável; decisões revertidas no fim da reunião; ironia e piada transcritas como requisito.

**Confiança padrão:** `inferido`.

## 4. Documentos e conversas escritas (`documento`, `conversa`)

PRD, e-mail, chat, wiki, planilha. Confira **versão e data** (documento antigo pode ter sido superado), autoria e se há aprovação. Em chats, decisões costumam estar enterradas no meio do fio e a conversa pode estar incompleta: registre a lacuna como pergunta. E-mail encaminhado traz cadeia de respostas e PII nas assinaturas.

## 5. Respostas às perguntas (`resposta`)

Cada resposta recebida vira uma fonte nova com ID, respondente (papel) e data. Atualize o requisito, troque a confiança para `confirmado` e acrescente a nova fonte a `origem`. Nunca substitua a origem antiga: a trilha mostra como o requisito evoluiu.

---

## Consolidação entre fontes

Precedência sugerida **apenas para orientar a pergunta**, nunca para resolver sozinho:
decisão explícita e recente de decisor identificado > documento aprovado vigente > ticket do dono do serviço > conversa informal > comportamento do código.

Conflito de regra de negócio nunca é resolvido pelo agente: vira linha em `Conflitos entre fontes` e pergunta bloqueante para o decisor.
