# Divulgação coordenada de vulnerabilidade

Quando alguém de fora (cliente, pesquisador, parceiro) reporta uma vulnerabilidade, o tratamento segue um processo, e não uma resposta improvisada. Referências: ISO/IEC 29147 (divulgação) e ISO/IEC 30111 (tratamento).

## Fluxo
1. **Recebimento:** canal único e público (ex.: security.txt, endereço de e-mail dedicado). Confirmação de recebimento em até 3 dias úteis.
2. **Triagem:** reproduzir, classificar e atribuir severidade contextual. Registrar como VULN-NNN com origem "reporte externo".
3. **Coordenação:** comunicar o reportador sobre prazo e status. Não divulgar antes da correção, salvo acordo.
4. **Correção:** pelo dono, dentro do SLA da severidade.
5. **Verificação:** reexecução do caso de abuso que reproduziu o problema.
6. **Divulgação:** quando a correção está em produção, com aviso de versão afetada e mitigação.
7. **Agradecimento e registro:** reconhecimento ao reportador, se ele concordar.

## Dado pessoal no reporte
Se o reporte envolve dado pessoal, o DPO é informado no mesmo dia da triagem. A comunicação à autoridade é decisão do DPO e do jurídico, não da equipe técnica.

## Prazos sugeridos
Reconhecimento em 3 dias úteis; decisão de triagem em 10 dias úteis; correção pelo SLA da severidade (ver `schema/security-rules.json`).
