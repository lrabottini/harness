# Teste exploratório com charter

Teste exploratório é aprendizado simultâneo ao teste: o testador projeta e executa ao mesmo tempo, guiado por uma missão (James Bach e Michael Bolton). Não substitui o automatizado; cobre o que o roteiro não previu.

## Charter (uma página por sessão)
- **Missão:** "Explorar cancelamento de pedido perto da janela de 24 horas para descobrir estados inconsistentes."
- **Área:** o que está em escopo e o que não está.
- **Recursos:** dados, contas, ferramentas de observação (logs, banco somente leitura).
- **Duração:** 60 a 90 minutos, sem interrupção.
- **Oráculo:** como saber que está errado (estado final, mensagem, log).
- **Resultado:** achados numerados, cada um virando CEN de automação quando possível.

## Heurísticas úteis (SFDPOT, James Bach)
- **Estrutura:** o que o sistema é (componentes, dependências).
- **Função:** o que o sistema faz (cada ação, cada regra).
- **Dados:** o que o sistema processa (valores extremos, formatos, volume).
- **Plataforma:** onde roda (navegador, rede, versão).
- **Operações:** como é usado (rotina, pico, erro do usuário).
- **Tempo:** quando as coisas acontecem (concorrência, prazo, fuso, horário de verão).

## Registro de sessão
Missão, data, duração, testador, o que foi feito, achados (número, passo, resultado esperado, resultado observado), dúvidas e áreas não exploradas. O registro é a evidência; "explorei bastante" não conta.

## Quando usar
Após os cenários automatizados de uma área de risco, antes de liberar uma funcionalidade nova, ou quando um defeito escapou e a causa ainda não está clara.
