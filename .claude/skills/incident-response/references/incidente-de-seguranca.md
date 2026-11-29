# Incidente de segurança

Incidente de segurança é o que compromete confidencialidade, integridade ou disponibilidade por ação maliciosa ou por falha explorável: acesso indevido, credencial exposta, código malicioso, abuso de uma vulnerabilidade. A referência clássica de tratamento é o guia de resposta a incidentes do NIST (SP 800-61) e a norma ISO/IEC 27035. As fases são parecidas nas duas.

## Fases
1. **Preparação:** funções, contatos, runbooks e ferramentas definidos antes do incidente.
2. **Detecção e análise:** confirmar que é incidente, avaliar o escopo e a severidade.
3. **Contenção, erradicação e recuperação:** isolar, remover a causa, restaurar. Contenção antes de erradicação, para não perder o rastro nem alertar o atacante sem preparo.
4. **Pós-incidente:** postmortem, lições e ações.

## Regras do harness
- **Preserve evidência antes de limpar:** logs, imagens de disco, estado de memória quando couber. Registre o que foi coletado e onde.
- **Rotacione credenciais expostas.** Remover o segredo do arquivo não basta, o valor continua válido (ver `security-testing/references` sobre rotação).
- **Vulnerabilidade tem registro próprio.** A causa técnica vira VULN-NNN na `security-testing`, com dono e prazo; o incidente referencia a VULN no campo `vuln`, ou diz "nenhuma" com o motivo.
- **Quem investiga é a segurança.** O agente organiza a linha do tempo e o registro; análise forense e decisão de contenção em produção são humanas.
- **Divulgação externa** segue o processo de divulgação coordenada (`security-testing/references/divulgacao-coordenada.md`), e a comunicação a autoridades e clientes passa pelo jurídico.
- **Dado pessoal envolvido** aciona o DPO no mesmo dia, como em qualquer incidente.

## Classe
Marque `classe: seguranca`. O verificador cobra a VULN relacionada.
