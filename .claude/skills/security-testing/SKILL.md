---
name: security-testing
description: Conduz a segurança da mudança como AppSec staff: modela ameaças (STRIDE e LINDDUN) com controle e caso por linha, gera o catálogo de casos de abuso a partir da matriz de autorização e das operações da spec, entrega os casos à test-implementation para automação, executa e normaliza SAST, segredos, dependências, SBOM, DAST e os próprios casos de abuso, faz triagem com severidade contextual e dono, envia cada vulnerabilidade para correção com prazo, detecta cadeias de ataque e abre falhas de retroalimentação para as fases que deixaram passar. Use antes do PR quando a mudança toca autenticação, autorização, entrada de usuário, dados pessoais, uploads, integrações ou dependências, e quando pedirem pentest, AppSec, vulnerabilidade, threat model, DAST, SBOM ou hardening.
---
# Testes de Segurança

## Fronteira
Esta skill é dona da **análise de segurança e da vulnerabilidade**: o que é caso de abuso, o que a ferramenta achou, o que é confirmado, quem corrige e quando (ver `docs/guardrails/agent-boundaries.md`). Não escreve o código do teste (test-implementation), não executa a suíte (test-execution), não corrige código (dono da correção, geralmente feature-development), não avalia base legal (lgpd-privacy-review) e não testa sistema de terceiros, produção ou redes externas.

## Procedimento
1. **Modelo de ameaças** em `05-security.md` (modelo em `templates/05-security.md`): STRIDE por componente e LINDDUN quando há dado pessoal. Cada AMEA aponta para um caso de recusa do catálogo (`references/stride-linddun.md`).
2. **Catálogo de casos de abuso:** `python .claude/skills/security-testing/scripts/sec_catalog.py --feature-dir docs/specs/<feature>`. Gera `evidence/seguranca/catalogo.json` e `catalogo.md`, com a matriz de autorização (papel × ação), as operações e as classes de dado. Regere sempre que a spec ou o 05 mudar.
3. **Automação em conjunto com a test-implementation:** entregue `catalogo.md`. Ela implementa os P1 em `tests/seguranca/` com o SEC-xxx no nome ou comentário (ver `references/casos-de-abuso-como-codigo.md`).
4. **Escopo do DAST** antes de qualquer execução dinâmica: `evidence/seguranca/escopo-dast.md` (modelo em `templates/escopo-dast.md`, regras em `references/dast-escopo-e-etica.md`). Alvo de paridade, nunca produção.
5. **Execute as ferramentas** e salve as saídas brutas em `evidence/seguranca/raw-<data>/` (comandos e versões em `references/ferramentas.md`). Execute também os casos de abuso pela test-execution, com o JUnit.
6. **Normalize:** `python .claude/skills/security-testing/scripts/sec_run.py --feature-dir docs/specs/<feature> --semgrep ... --gitleaks ... --deps ... --zap ... --abuse-junit ... [--sbom ...]`. Gera `achados-brutos.json`, com os casos P1 não executados listados.
7. **Triagem:** `python .claude/skills/security-testing/scripts/sec_triage.py --feature-dir docs/specs/<feature> --root . --today AAAA-MM-DD`. Cria `VULN-NNN` (solicitação de correção, uma por achado), `registro.md`, `envio-correcao.md` (pacote por dono), e uma FAL com ACAO para cada escape. Falso positivo só entra com decisão em `triagem.json` e prova existente (ver `references/severidade-contextual.md`).
8. **Cadeias:** a triagem agrupa achados por componente. Avalie cada cadeia como caminho, não como itens (`references/cadeia-de-ataque.md`).
9. **Envio para correção:** o `envio-correcao.md` é o pacote. Abrir ticket no sistema de tickets exige conector configurado; até lá, o pacote é entregue ao dono com prazo.
10. **Reexecute** as ferramentas depois das correções e rode `sec_triage.py` de novo: achado que não reaparece, na fonte que foi executada, vira `resolvida-verificada` e a FAL associada vira `tratada`.
11. **Portão G6:** `python .claude/skills/security-testing/scripts/security_check.py --feature-dir docs/specs/<feature> --root . --today AAAA-MM-DD`.

## Severidade e bloqueio
Crítica e alta abertas bloqueiam o G6. Média tem plano com prazo. Baixa vai para o backlog. O contexto pode subir a severidade (componente sensível, dado pessoal, rota pública); só a triagem humana pode rebaixá-la, com prova. Prazo por severidade: crítica 7 dias, alta 14, média 30, baixa 90 (`schema/security-rules.json`).

## Regras de vulnerabilidade
- Toda vulnerabilidade confirmada tem VULN-NNN, dono, prazo e regressão obrigatória (um caso SEC-xxx). Sem regressão, não há como provar a correção.
- Achado de ferramenta é **hipótese** até ser confirmado (caso reproduzido, requisição, trecho de código). A triagem registra a confirmação.
- Falso positivo sem prova não existe. Risco aceito tem dono, prazo e motivo, e continua aberto.
- Segredo exposto: rotação registrada em `docs/security/rotacao.md` antes de considerar o achado tratado. O histórico do git continua expondo o valor antigo; a decisão de reescrever o histórico é registrada.
- Dado pessoal em vulnerabilidade: DPO informado; comunicação à autoridade é decisão do DPO e do jurídico.

## Recuperação de falhas
| Sintoma | Causa provável | Ação |
|---|---|---|
| `security_check.py` aponta caso P1 sem teste | Catálogo gerado, teste não escrito | Entregue `catalogo.md` à `test-implementation` e confira o SEC-xxx no nome do teste |
| DAST sem escopo registrado | Execução dinâmica sem autorização | Registre alvo de paridade, autorização e janela em `escopo-dast.md` antes de rodar |
| Segredo detectado | Valor no código ou no histórico | Rotacione o segredo e registre em `docs/security/rotacao.md`; remover do arquivo não basta |
| Falso positivo sem prova | Descarte por opinião | Anexe a prova do caminho inalcançável em `triagem.json`; sem prova o achado continua aberto |
| Ferramenta indisponível (Semgrep, ZAP e outras) | Ambiente sem a ferramenta | Registre em Não revisado, com o motivo; não omita a categoria nem aprove por ausência de achado |

## Retroalimentação
Cada vulnerabilidade que escapou de uma fase anterior vira uma FAL com ação na fase de origem. Quem aceita a ação revisa a regra daquela fase (por exemplo, a spec passa a exigir o caso de abuso da matriz; o solution-architecture passa a exigir o controle de criptografia). A ação só fecha com teste de regressão e entrada no histórico da skill alvo. O `security_check.py` reprova escape sem falha registrada e causa "a definir" na falha. Ver `docs/guardrails/retroalimentacao.md`.
Atrito durante o uso (instrução que falha, verificador que erra, referência desatualizada, guard que bloqueia o que não devia) é registrado com a skill `harness-feedback` (`papercut_new.py`), sem esperar virar falha.

## Metodologias
| Referência | Uso |
|---|---|
| `references/stride-linddun.md` | Modelagem de ameaças, quatro perguntas, STRIDE, LINDDUN |
| `references/mapa-owasp-attck.md` | WSTG, ASVS, ATT&CK e CWE por tipo |
| `references/casos-de-abuso-como-codigo.md` | Caso de abuso que prova a recusa |
| `references/ferramentas.md` | Comandos, entradas e formatos |
| `references/severidade-contextual.md` | Base, contexto e rebaixamento com prova |
| `references/cadeia-de-ataque.md` | Caminho de ataque e elo de corte |
| `references/sbom-e-proveniencia.md` | SBOM, SLSA e pacote novo |
| `references/dast-escopo-e-etica.md` | Escopo, autorização e parada |
| `references/divulgacao-coordenada.md` | Reporte externo: ISO/IEC 29147 e 30111 |
| `references/secure-by-design.md` | Princípios de desenho |
| `references/samm-autoavaliacao.md` | Maturidade por função e prática |

## Verificação (portão G6)
`security_check.py` sem bloqueante. Ressalvas (importante) são respondidas no PR. O checador confere: catálogo e achados presentes; teste para cada caso; caso P1 executado; controle com caso de recusa; registro com severidade, dono e prazo; crítica e alta abertas; prazo vencido; falso positivo com prova; cadeias; SBOM; DAST com escopo de paridade e autorização; segredo com rotação; escape com FAL; falha com causa a definir.

## Saída
- `05-security.md`, `evidence/seguranca/` (catálogo, saídas brutas, normalizado, sbom, escopo)
- `docs/security/` (registro, vulns, envio, rotação)
- `docs/retro/` (FAL e ACAO para escapes)

## Não faz
Escreve o código do teste · executa suíte e gates · corrige código · testa produção ou terceiros sem autorização escrita · marca falso positivo sem prova · rebaixa severidade sem triagem · decide base legal · fecha vulnerabilidade sem reexecução.
