# Incidente de privacidade (art. 48)

Incidente é qualquer acesso não autorizado, vazamento, perda, alteração ou destruição de dado pessoal. Nem todo incidente exige comunicação; a decisão é do DPO, e precisa estar registrada.

## Fluxo
1. **Detecção:** por qualquer fonte (monitoramento, security-testing, reporte externo, auditoria).
2. **Contenção:** interromper o vazamento, preservar evidência, sem apagar logs.
3. **Triagem:** dado envolvido, titulares afetados, classe do dado, risco ao titular. Registro em `docs/privacidade/incidentes/INC-NNN.md`.
4. **Decisão de comunicação:** DPO e jurídico decidem se comunicam à ANPD e aos titulares, e registram a decisão e a razão. Prazo conforme a regulamentação vigente.
5. **Erradicação e recuperação:** a causa raiz é corrigida pelo dono.
6. **Retroalimentação:** se o incidente escapou de uma fase anterior, abre-se FAL com ACAO na fase de origem (ver `docs/guardrails/retroalimentacao.md`).

## Campos obrigatórios em INC-NNN
origem (fase onde deveria ter sido pego) · detectada · status · anpd (comunicada em data, ou não necessária com motivo) · titulares comunicados · FAL associada quando houver escape.

## Coordenação com segurança
Incidente que é também vulnerabilidade tem um VULN no registro do security-testing e um INC aqui. Os dois se referenciam; o registro de incidente é de privacidade, a correção técnica é de segurança.

## Modelo de comunicação
Modelo em `templates/incidente-privacidade.md`: fatos, dados envolvidos, titulares, riscos, medidas tomadas, medidas para os titulares.
