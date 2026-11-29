# Incidente de privacidade (art. 48): o conhecimento

Incidente é qualquer acesso não autorizado, vazamento, perda, alteração ou destruição de dado pessoal. Nem todo incidente exige comunicação à ANPD e ao titular: a decisão é do DPO e do jurídico e precisa estar registrada.

## Quem faz o quê
A **condução do incidente** (declaração, linha do tempo, mitigação, comunicação, postmortem, ações e devolução à fase de origem) é da skill `incident-response`, que é a única dona do registro em `docs/incidentes/INC-NNN.md`. Esta skill, `lgpd-privacy-review`, mantém o que **evita** o incidente e o conhecimento jurídico-técnico de que o DPO e a equipe precisam.

## Conhecimento do art. 48
- A comunicação à autoridade e ao titular é exigida quando o incidente puder acarretar risco ou dano relevante. A avaliação da relevância é do DPO, com o jurídico.
- O prazo é definido pela regulamentação da ANPD vigente. Confirme a resolução atual antes de citar qualquer prazo.
- O conteúdo da comunicação inclui a natureza dos dados afetados, os titulares envolvidos, as medidas técnicas e de segurança adotadas, os riscos, os motivos de eventual demora e as medidas para reverter ou mitigar. A equipe técnica reúne esses fatos; a redação final é do DPO e do jurídico.

## Controles que evitam o incidente (desta skill)
Inventário de cópias (log, backup, fila, terceiro) com retenção executada e testada, dado pessoal fora de log, operador com contrato, transferência com mecanismo e anonimização testada. Quando um incidente escapa por um controle que faltou, a causa volta como FAL com ação na fase de origem, que costuma ser a especificação.

## Verificação
O `privacy_check.py` não lê registros de incidente. O `incident_check.py` exige DPO informado e decisão registrada nos incidentes com dado pessoal.
