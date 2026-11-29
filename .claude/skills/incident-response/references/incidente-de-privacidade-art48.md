# Incidente de privacidade (LGPD, art. 48)

Quando há incidente de segurança que possa acarretar risco ou dano relevante aos titulares, a lei prevê comunicação à autoridade nacional (ANPD) e ao titular. Este documento resume o que a equipe técnica registra. **Interpretar se o caso exige comunicação, e quando, é do DPO e do jurídico**, e o prazo é definido pela regulamentação da ANPD vigente: confirme a resolução atual antes de qualquer prazo.

## O que a equipe técnica faz
1. **Informar o DPO no mesmo dia** da triagem: campo `dpo_informado_em`.
2. **Fornecer os fatos** que a decisão exige, sem interpretá-los juridicamente.
3. **Registrar a decisão** no campo `anpd`, em um destes formatos:
   - `comunicada em AAAA-MM-DD`
   - `não necessária — motivo`
   - `em avaliação até AAAA-MM-DD` (permitido só enquanto o incidente não está fechado, e o prazo precisa ser cumprido)
4. **Registrar a situação dos titulares** no campo `titulares`.
5. **Preservar evidência** antes de eliminar logs e cópias.

## Conteúdo da comunicação (art. 48, §1º)
A comunicação deve trazer, entre outros elementos, a natureza dos dados pessoais afetados, informações sobre os titulares envolvidos, as medidas técnicas e de segurança adotadas, os riscos relacionados ao incidente, os motivos de eventual demora e as medidas adotadas ou que serão adotadas para reverter ou mitigar os efeitos. Esses são os fatos que o registro do incidente deve reunir.

## Verificação
O `incident_check.py` bloqueia o incidente com `dados_pessoais: sim` sem DPO informado e sem decisão registrada, bloqueia o fechamento com a decisão "em avaliação" e bloqueia avaliação com prazo vencido. Ele não avalia se a decisão está correta.

## Relação com a skill de privacidade
`lgpd-privacy-review` define os controles que evitam o incidente (inventário, cópias, retenção) e a referência de base legal; esta skill conduz o incidente em si e é a única dona do registro. A causa que escapou do desenho vira FAL na fase de origem, tipicamente a especificação.
