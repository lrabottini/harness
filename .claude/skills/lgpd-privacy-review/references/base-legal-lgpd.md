# Base legal: o que a LGPD exige e o que o harness verifica

Resumo operacional da Lei 13.709/2018 para quem projeta e implementa. **Não é parecer jurídico.** Bases, interpretações e decisões de risco são do DPO e do jurídico.

| Dispositivo | Exigência | O que o harness verifica |
|---|---|---|
| Art. 5º | Definições: dado pessoal, sensível, anonimizado, operador, controlador | Classe de cada campo no inventário |
| Art. 6º | Princípios: finalidade, adequação, necessidade, livre acesso, qualidade, transparência, segurança, prevenção, não discriminação, responsabilização | Finalidade por campo; minimização; registro de atividades |
| Art. 7º | Bases para dado pessoal (dez hipóteses) | Base da lista do schema, por campo |
| Art. 11 | Bases para dado sensível (oito hipóteses, mais restritas) | Base da lista de sensível; aprovação do DPO |
| Art. 14 | Dado de criança e adolescente: melhor interesse e consentimento do responsável | Classe menor exige DPO |
| Art. 15 e 16 | Término do tratamento e eliminação | Retenção declarada e rotina por cópia (PRV-RET) |
| Art. 18 | Nove direitos do titular | Matriz de direitos com capacidade, endpoint ou processo e teste (PRV-DIR) |
| Art. 20 | Revisão de decisão automatizada e informação sobre critérios | Seção de decisão automatizada |
| Art. 33 | Transferência internacional: mecanismos permitidos | Operador com transferência exige mecanismo |
| Art. 37 | Registro das operações de tratamento | Arquivo de registro referenciado e atualizado |
| Art. 38 | Relatório de impacto (RIPD) quando a ANPD solicitar ou em alto risco | Gatilhos objetivos e RIPD concluído |
| Art. 46 a 49 | Segurança, boas práticas e comunicação de incidente | Verificado pela `incident-response` (`incident_check.py`): DPO informado e decisão de comunicação registrada |

## Regra de ouro
Dado pessoal sem base, sem finalidade ou sem prazo não entra no sistema. A base é escolhida antes do campo, e não depois.

## Quem decide o quê
- **Controle técnico (esta skill):** que o controle existe, funciona e é testado.
- **Base legal e interpretação (DPO e jurídico):** qual base, se a finalidade é compatível, se a transferência é permitida, se o RIPD é necessário, se a comunicação de incidente é obrigatória.
- **Classe de dado (spec-writing propõe):** esta skill valida.
