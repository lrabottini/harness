# Níveis de teste e pirâmide

A pirâmide (Mike Cohn; popularizada por Martin Fowler) distribui o esforço: muitos testes rápidos na base, poucos lentos no topo. O objetivo é feedback rápido e detecção do defeito no menor nível que o revela.

## Níveis e critério de uso
| Nível | O que verifica | Velocidade | Quando é a escolha certa |
|---|---|---|---|
| Unitário | Uma regra, um cálculo, uma transição | Milissegundos | Regra de negócio, tabela de decisão, valor-limite, propriedade |
| Integração | Uma fronteira real (banco, fila, HTTP, serialização) | Segundos | Consulta, transação, mensagem, idempotência, ordem |
| Contrato | Compatibilidade entre dois lados | Segundos | Operação ou mensagem exposta a outro time |
| E2E | Jornada completa pela interface ou pela API pública | Minutos | Caminho crítico de negócio, com justificativa |
| Performance | Resposta sob carga e falha | Minutos a horas | SLO e QAS |
| Segurança | Abuso e controle de acesso | Variável | Matriz de autorização, entrada de usuário |
| Exploratório | O que o roteiro não previu | Sessão controlada | Áreas de risco, após testes automatizados |

## Regras
- **Desça sempre que possível.** Um cenário de e2e que pode ser verificado em integração deve descer. Justifique o que não desce.
- **Cada e2e exige justificativa de jornada crítica.** O checador sinaliza quando e2e passa de 30% dos cenários.
- **Regra de negócio não fica só em e2e.** Se a regra só é testada pela interface, qualquer mudança de tela quebra a regra sem aviso.
- **Contrato substitui parte da integração entre times.** Teste de contrato não exige ambiente integrado completo.
- **Performance tem ambiente próprio.** Não se mede carga em ambiente compartilhado com outros testes.

## Forma da pirâmide que o checador espera
Maioria em unitário e integração. E2E até 30%, de preferência menos. Performance e segurança são contados à parte, porque dependem de ambiente. Exploratório é desejável, não conta para a pirâmide.

## Anti-padrões
- **Sorvete (inverted pyramid):** muito e2e, pouco unitário. Lento, frágil, caro de manter.
- **Pirâmide sem integração:** unitário sem fronteira real. Passa e falha em produção por causa de banco e fila.
- **Cobertura de linha como meta:** atinge 90% com testes sem asserção. Cobertura é diagnóstico, não critério de qualidade.
