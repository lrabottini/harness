# DAST: escopo, autorização e ética

Teste dinâmico ataca um sistema em execução. Sem escopo claro, ele pode atingir quem não autorizou.

## Escopo obrigatório (`evidence/seguranca/escopo-dast.md`)
- **Alvo:** endereço exato do ambiente de paridade. Nunca produção, nunca terceiros.
- **Autorização:** quem aprovou, em que data, por escrito.
- **Ferramenta e perfil:** baseline (passivo) ou full (ativo, mais agressivo); a escolha é registrada.
- **Janela:** data e horário, com o time de operação avisado.
- **Limites:** taxa de requisições, duração máxima, o que não pode ser testado (ex.: formulários de pagamento de sandbox de terceiro).
- **Parada:** quem pode interromper e como.

## Regras
- O DAST em paridade não gera dado real: a massa é sintética, como em todo teste.
- Alvo de terceiro só com autorização escrita do terceiro.
- Achado de DAST que pareça exploração real (dado de cliente retornado) interrompe o teste e vira incidente.
- Falso positivo de DAST é registrado com a requisição e a resposta como prova.

## Ética
Testar o que foi autorizado. Não divulgar achado fora do canal definido. Não manter cópia de dado obtido durante o teste.
