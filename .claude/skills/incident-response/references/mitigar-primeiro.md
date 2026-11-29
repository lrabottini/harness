# Mitigar primeiro

A primeira meta de um incidente é parar o impacto, e não achar a causa. Entender por que quebrou é importante, mas vem depois, com o usuário já protegido.

## Alavancas de mitigação, da mais segura à mais arriscada
1. **Desligar a flag** que ligou o comportamento novo (kill switch): segundos, sem deploy.
2. **Reverter o deploy** para a versão anterior pela pipeline.
3. **Desviar ou degradar**: tirar a instância ruim do balanceador, ligar o modo degradado, limitar a taxa.
4. **Escalar recursos**: mais instâncias ou capacidade, quando a causa é carga.
5. **Corrigir adiante** (hotfix): só quando as alternativas acima não existem. É a opção de maior risco e entra no fluxo de mudança emergencial.

## Regras
- **Prefira o que é reversível e rápido.** Mitigação que não desfaz é uma segunda aposta.
- **Verifique a mitigação com métrica**, não com a sensação de que melhorou: o horário de mitigação só vale quando o indicador voltou ao normal.
- **Preserve evidência antes de limpar** em incidente de segurança ou privacidade: logs, imagens, estados. Limpar primeiro apaga o que a investigação e a decisão do DPO precisam.
- **Siga o runbook** do serviço (ver `product-technical-docs`). Runbook que não ajudou vira papercut e ação do postmortem.
- **Não faça duas mudanças ao mesmo tempo.** Fica impossível saber qual funcionou.

## Registro
`acao_mitigacao` e o horário de `mitigacao` no cabeçalho do incidente. Eles definem o tempo de restauração usado nas métricas.
