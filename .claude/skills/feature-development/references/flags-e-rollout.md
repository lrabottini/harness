# Feature flags e rollout

Flag separa o deploy do lançamento: o código entra em produção desligado e é ligado quando estiver pronto. Isso permite desfazer em segundos, sem novo deploy.

## Quando usar
- Mudança de comportamento visível ao usuário ou a outro sistema.
- Mudança com risco de reversão lenta (migração em etapas, integração externa).
- Lançamento gradual (canário, percentual de usuários, um cliente piloto).

Não use flag para esconder código incompleto por muito tempo, nem como configuração permanente. Configuração que nunca muda é configuração, não flag.

## Ciclo de vida
1. **Criação:** nome descritivo, dono, data de remoção prevista. Registre no código: `harness:flag <nome> remove-ate AAAA-MM-DD`.
2. **Desligada por padrão** em produção.
3. **Ligação gradual:** equipe interna, depois percentual pequeno, depois o restante, medindo erro e latência em cada passo.
4. **Kill switch:** desligar a flag precisa restaurar o comportamento antigo sem deploy e sem migração.
5. **Remoção:** quando estável, remova a flag e o caminho antigo. A data de remoção é obrigatória; o checador sinaliza flag sem ela.

## Regras
- Os dois caminhos (ligado e desligado) são testados (ver `test-scenarios`).
- Flag não muda a forma dos dados: a versão nova e a antiga leem e escrevem o mesmo formato enquanto a flag existe.
- Flag com mais de um mês sem remoção é dívida, e entra na revisão mensal do time.

## Critério de desligar
Desligue (kill switch) quando: erro acima do limite do SLO, latência de cauda subindo, reclamação de cliente com padrão, ou dado inconsistente. A decisão não exige aprovação prévia; a análise vem depois.
