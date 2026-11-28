# Juízo de staff na implementação

Staff não é quem escreve mais código. É quem decide o que vale ser escrito, com que risco, e quando parar. Esta página é o critério para essas decisões. Ela não substitui a spec nem a arquitetura: aplica-as com cuidado.

## Parar e escalar (não resolver sozinho)
- A spec está ambígua no ponto que o código precisa decidir. Pare, registre a pergunta e escale ao dono da spec. Não escolha por conta própria.
- O código real contradiz a arquitetura aprovada. Abra CR (ver `desvios-e-cr.md`) antes de seguir.
- O teste vermelho exige mudança de contrato, migração destrutiva ou dado pessoal novo. Essas três coisas têm dono fora da fatia.
- Duas fatias precisam mudar o mesmo módulo ao mesmo tempo. Combine a ordem antes de codar.
- Você descobre um defeito em produção não relacionado. Registre e separe; não misture na mudança.

## Raio de impacto e reversibilidade
Antes de cada fatia, responda por escrito (no rascunho do PR):
1. **Quem é afetado se der errado?** Usuário, outro time, integração, dado, financeiro.
2. **Quanto tempo leva para reverter?** Flag desligada em segundos, deploy anterior em minutos, migração destrutiva: não reverte.
3. **O que não dá para desfazer?** Esse ponto exige flag, passo separado ou aprovação extra.

Regra: mudança reversível em minutos pode ir com revisão normal. Mudança sem reversão precisa de flag, plano de correção e aprovação explícita.

## Tamanho e fatiamento
- PR pequeno é revisado com qualidade. Acima de 20 arquivos ou 400 linhas, o checador sinaliza.
- Fatia vertical: entrega um comportamento completo, ponta a ponta, mesmo que pequeno.
- Refatoração e mudança de comportamento não ficam no mesmo PR. Primeiro a refatoração, com testes verdes; depois o comportamento.

## Mínimo suficiente
Implemente o que o teste da fatia exige. Três armadilhas comuns:
- **Generalizar antes da hora:** abstração para um caso que ainda não existe.
- **Preparar para o futuro:** parâmetro, configuração ou tabela que a spec não pede.
- **Aproveitar a viagem:** corrigir o vizinho "já que estou aqui". Registre como item separado.

## Autoria da revisão
Antes de pedir revisão, faça você mesmo a leitura do diff como revisor cético:
- Algum arquivo está ali que não deveria?
- Há algo que o teste não prova?
- O que acontece no pior caso (entrada vazia, serviço fora, concorrência)?
- A mensagem de erro serve para quem vai ler o log às três da manhã?

O code-reviewer é a segunda leitura, não a primeira.

## Comunicar a decisão
Todo PR tem uma descrição com: o que muda e por quê, a referência à spec (RF, RN, CEN), o raio de impacto, o plano de reversão, o que **não** foi feito e por quê, e as dúvidas em aberto. Quem revisa não deve precisar adivinhar a intenção.

## Quando recusar
Não implemente se: a spec não está aprovada; a branch é protegida; o escopo não foi declarado; o pedido exige segredo, dado pessoal real ou acesso a produção; ou o código entregaria algo que a própria spec proíbe. Recusar com o motivo escrito é uma entrega.
