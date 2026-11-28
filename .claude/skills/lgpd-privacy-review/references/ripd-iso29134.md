# RIPD (avaliação de impacto) com ISO/IEC 29134

O RIPD descreve o tratamento, avalia riscos aos direitos do titular e propõe medidas. A metodologia de referência é a ISO/IEC 29134 (guia para avaliação de impacto de privacidade).

## Gatilhos objetivos (o checador calcula)
- Dado sensível (art. 5º, II).
- Dado de criança ou adolescente.
- Decisão automatizada que afeta o titular.
- Modelo de IA que trata dado pessoal.
- Larga escala (declarada pelo DPO).

Gatilho presente sem RIPD concluído é bloqueante. A decisão de que o RIPD não é necessário, mesmo sem gatilho, é registrada com motivo.

## Estrutura (ISO/IEC 29134)
1. Descrição do tratamento: dados, finalidades, fluxos, cópias, operadores.
2. Necessidade e proporcionalidade: base, minimização, retenção.
3. Riscos aos titulares: LINDDUN por fluxo (ver `linddun-privacidade.md`), com probabilidade e impacto.
4. Medidas: controle e teste por risco.
5. Parecer do DPO e registro da decisão.

Modelo em `templates/RIPD.md`.
