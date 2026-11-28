# Exemplo: três fontes, um requisito, um conflito

Dados fictícios, sem pessoas reais.

## As fontes

**SRC-01 · itsm · PAG-231#descricao** (solicitante: Operações)
“Quando o cliente cancela o pedido, o estoque não volta. Precisamos que o cancelamento devolva o item e avise o cliente.”

**SRC-02 · codigo · src/orders/cancel.ts:42** (commit a1b2c3d)
Se o pedido está `SHIPPED`, lança erro. Senão, define `CANCELLED`. Comentário na linha 47: “estoque não é devolvido aqui”. Teste `cancel.spec.ts:18`: “não cancela pedido enviado”.

**SRC-03 · video · 00:12:31–00:13:05** (Operações)
“Depois que enviou não cancela mais, mas a gente aceita até vinte e quatro horas se foi boleto.”

## Passo 2: afirmações atômicas

| # | Afirmação | Âncora | Natureza |
|---|---|---|---|
| a1 | Cancelamento deve devolver item ao estoque | SRC-01 | necessidade |
| a2 | Cliente deve ser avisado | SRC-01 | necessidade |
| a3 | Hoje o estoque não é devolvido | SRC-02 :47 | comportamento atual |
| a4 | Pedido enviado não cancela | SRC-02 :42, teste :18 | comportamento atual |
| a5 | Boleto: aceita cancelamento até 24 h após envio | SRC-03 00:12:31 | regra (voz) |

## Passos 3 e 4: formato padrão e consolidação

```
### RF-001 · Cancelar pedido
- tipo: RF
- prioridade: Must
- descricao: Quando o cliente cancela um pedido cancelável, o sistema deve mudar o status para CANCELADO e devolver os itens ao estoque.
- ator: Cliente
- gatilho: O cliente solicita o cancelamento na área de pedidos.
- resultado: Pedido CANCELADO e estoque atualizado.
- criterio_aceite: Dado o pedido P-100 pago e não enviado com 2 unidades do item X, Quando o cliente cancela, Então o status é CANCELADO e o estoque de X aumenta em 2.
- origem: SRC-01 (PAG-231#descricao); SRC-02 (src/orders/cancel.ts:42,47)
- confianca: inferido
- dados_pessoais: nenhum
- status: rascunho

### RN-001 · Janela de cancelamento
- tipo: RN
- prioridade: Must
- descricao: Pedido enviado não pode ser cancelado, exceto boleto em até 24 h.
- regra: ENVIADO → bloqueia; ENVIADO + boleto + até 24 h → permite
- origem: SRC-02 (src/orders/cancel.ts:42); SRC-03 (00:12:31)
- confianca: hipotese
```

O requisito de notificação (a2) vira RF-002. O número “vinte e quatro” veio de voz, então gera pergunta de confirmação escrita.

```
## Conflitos entre fontes
| ID | Tema | Fonte A | Versão A | Fonte B | Versão B | Status | Decisor |
| CONF-01 | Cancelar pedido enviado | SRC-02 | código bloqueia todo pedido ENVIADO | SRC-03 | aceita até 24 h para boleto (ouvido) | aberto | Gerente de Operações |
```

## Passo 5: perguntas geradas

O `gap_check.py` produz, entre outras: o conflito CONF-01 para o decisor, a pergunta “intencional ou defeito?” sobre o código, a confirmação por escrito dos valores ouvidos, o critério de aceite em Dado/Quando/Então e a classificação de dados pessoais do aviso por e-mail.
Rode `examples/01-requirements.incomplete.md` para ver a saída completa.
