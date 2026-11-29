# Retroalimentação: toda falha muda a fase que deveria tê-la pego

Uma falha não termina quando é corrigida. Ela termina quando a fase responsável por não tê-la pego revisa a regra, o método, o conhecimento ou o processo que falhou, e a revisão fica verificada por teste.

## O que é uma falha (para este registro)
Qualquer um destes casos, em qualquer fase, inclusive no próprio harness:
- defeito que chegou a uma fase posterior à que deveria ter sido pego (escape);
- defeito encontrado em produção, em homologação ou num teste de ponta a ponta;
- regra ou checador que não pegou um problema que deveria pegar;
- processo que atrasou, bloqueou sem motivo ou foi contornado;
- falsa aprovação (algo aprovado num portão que depois se mostrou errado).

Não é falha: ajuste de preferência, mudança de escopo aprovada por CR, ou defeito sem efeito e sem causa de processo.

## Registro
- **FAL-NNN** (`docs/retro/falhas/`): o que aconteceu, onde era para ser pego (`origem`), onde foi pego (`detectada`), causa raiz e o **gap do processo**: qual regra, checagem ou fase deveria ter barrado.
- **ACAO-NNN** (`docs/retro/acoes/`): o que a skill alvo muda para que a falha não se repita. Tipo: regra (checador ou gate), método (referência), conhecimento (vocabulário, checklist, lexicon), processo (portão ou ordem), template ou ferramenta.

Modelos: `templates/FAL.md` e `templates/ACAO.md`.

## Regra de ouro
Toda FAL tem ao menos uma ACAO. Quando a falha é baixa e não há ação possível, a justificativa é escrita e aprovada pelo dono da fase.

## O que a skill alvo faz
1. **Antes de rodar**, cada skill lê as ACAO abertas em que ela é alvo e aplica o que for pertinente.
2. **Ao receber uma ACAO**, a skill alvo analisa o gap, decide a mudança e a implementa **na própria skill**: no checador, no método de referência ou no vocabulário.
3. **Teste de regressão obrigatório:** a falha original vira um caso reproduzível nos testes da skill (`examples/test-*.sh`). Se o caso não é reproduzível, a ação não está implementada.
4. **Entrada no histórico** da skill (`CHANGELOG.md` dentro da pasta da skill) com o ID da ACAO.
5. Só então a ACAO muda para `implementada`.

## Quem é dono da decisão
A skill alvo decide a mudança na sua própria fase. Se a mudança afeta outra fase (por exemplo, a spec precisa de um campo novo que a arquitetura consome), a ação é dividida, com uma ACAO por skill alvo.

## Cadência e escalonamento
- **Por feature:** falha alta aberta bloqueia a entrega da feature (`retro_check.py --feature`).
- **Recorrência:** duas ou mais falhas com mesma origem e tipo, sem ação implementada, viram alerta. Três ou mais viram revisão obrigatória do método da fase, decidida pelo dono do harness.
- **Mensal:** `retro_report.py` mostra falhas por origem, por tipo, recorrências e ações abertas por skill. Quem tem ação aberta há mais de 14 dias é cobrado no fechamento.

## Por que isso é necessário
Sem retroalimentação, o harness repete os mesmos erros com roupa nova: a spec aceita o mesmo tipo de ambiguidade, o teste mantém o mesmo tipo de asserção fraca, o checador ignora o mesmo tipo de contrato. Cada falha que vira regra fica mais difícil de repetir.

## Papercuts: o sinal que antecede a falha
Nem todo atrito merece uma FAL. Instrução ambígua, verificador que contradiz o exemplo, comando documentado que falha, guard que bloqueia o que não devia: isso é um **papercut**, registrado na hora pela skill `harness-feedback` (`papercut_new.py`), em `docs/retro/papercuts/`. O número é reservado de forma atômica, então duas sessões nunca sobrescrevem uma à outra.

A triagem é semanal. Três papercuts abertos na mesma skill e componente, ou um de severidade alta confirmado, são promovidos a FAL com ACAO. Papercut resolvido aponta a versão da correção. Papercut não contém segredo, dado pessoal nem conteúdo de prompt, e as métricas são por skill, nunca por pessoa.
