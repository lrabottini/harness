# Teste de transição de estados

Boris Beizer (*Software Testing Techniques*) descreve o teste de transição de estados: para um sistema com estados e eventos, testar cada transição válida e tentar cada transição proibida. O erro mais comum em regra de ciclo de vida não é a transição feita errado, é a transição que nunca deveria existir e que o sistema permite.

## Procedimento
1. **Modele os estados** do ciclo de vida (PAGO, ENVIADO, CANCELADO).
2. **Liste os eventos** que causam transição (cancelar, enviar, pagar).
3. **Monte a tabela de estado × evento** (ver `tabelas-de-decisao-e-estados.md` na especificação): cada célula é uma transição válida ou uma proibição explícita.
4. **Gere um caso por célula**: para as válidas, confira o estado final; para as proibidas, confira que o evento é recusado e o estado não muda.
5. **Cubra sequências**: um caminho que passa por três estados (pagar, enviar, cancelar) revela transições que só são proibidas depois de outra.

## Cobertura
- Cobertura de transições: cada transição válida exercitada.
- Cobertura de transições proibidas: cada proibição tentada.
- Cobertura de sequências: caminhos de comprimento dois ou três.

## Armadilhas
- Testar só as transições felizes; as proibidas são onde estão os defeitos de ciclo de vida.
- Estado implícito, sem nome, impossível de testar isoladamente.
- Proibição que o sistema aceita silenciosamente, sem erro: o teste precisa checar o estado final, não só a ausência de exceção.

## No harness
`scenarios_check.py` exige cenário de transição válida e de transição proibida quando a spec tem estados.
