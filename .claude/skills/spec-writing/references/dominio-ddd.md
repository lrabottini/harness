# Modelagem de domínio (Domain-Driven Design)

Eric Evans (*Domain-Driven Design*, 2003) e Vaughn Vernon (*Implementing Domain-Driven Design*, 2013) propõem modelar o negócio com a linguagem dele. Na especificação, isso significa que os termos usados nos comportamentos são os do negócio, com definição única.

## Conceitos úteis na especificação
- **Linguagem ubíqua:** cada termo tem uma definição no glossário, e a mesma palavra não designa dois conceitos.
- **Contexto delimitado (bounded context):** fronteira onde um modelo vale. "Pedido" no faturamento e "pedido" na logística podem ser coisas diferentes; a especificação declara em qual contexto está.
- **Entidade:** objeto com identidade própria ao longo do tempo (o pedido P-100).
- **Objeto de valor:** definido pelos atributos, sem identidade (um valor monetário de R$ 100).
- **Agregado:** conjunto de entidades tratado como unidade de consistência, com uma raiz que garante as regras internas.
- **Evento de domínio:** algo que aconteceu e que o negócio importa (pedido cancelado).

## Como aplicar sem prescrever arquitetura
A especificação descreve os conceitos e suas regras; não define classes, tabelas ou módulos. O modelo de agregados é uma declaração de consistência ("o estoque e o pedido mudam juntos ou não mudam"), e a arquitetura decide como garantir isso.

## Armadilhas
- Glossário que copia o dicionário e não define o uso do negócio.
- Contexto não declarado: o mesmo termo vira duas regras conflitantes.
- Agregado grande demais, que bloqueia a concorrência sem necessidade. A regra de consistência deve ser mínima.

## Verificação
Termos ambíguos são detectados pelo `spec_check.py` como termos vagos. A coerência do glossário é revisão humana com o especialista do domínio.
