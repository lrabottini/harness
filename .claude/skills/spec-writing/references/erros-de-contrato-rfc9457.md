# Erros de contrato (RFC 9457, Problem Details)

A RFC 9457 (que substitui a RFC 7807) define um formato padrão para respostas de erro em HTTP: um documento com `type`, `title`, `status`, `detail` e `instance`, com extensões. Na especificação, o erro é parte do contrato, tão importante quanto o sucesso.

## O que a especificação declara por erro
- **Código estável** (`code`), que o consumidor pode tratar sem depender do texto.
- **Condição exata** em que ocorre, em termos verificáveis (o pedido está ENVIADO e a janela de 24 horas terminou).
- **Status HTTP** ou equivalente no protocolo usado, quando houver.
- **Se é retentável** e em que condição (erro transitório versus erro de negócio).
- **O que o cliente recebe e o que não recebe** (sem detalhe interno, sem stack trace).

## Taxonomia útil
| Classe | Exemplo | Retentável? |
|---|---|---|
| Erro de entrada | campo obrigatório ausente | não, corrigir a chamada |
| Erro de autorização | papel sem permissão | não |
| Erro de estado de negócio | pedido já enviado | não |
| Erro transitório | serviço indisponível | sim, com espera crescente |
| Erro de conflito | versão otimista divergente | sim, após releitura |

## Armadilhas
- Erro genérico ("erro inesperado") sem código: impossível de tratar.
- Mesmo código para condições diferentes: o consumidor não distingue.
- Mudar o código de um erro sem versionar: quebra quem já trata o código antigo.

## Verificação
Cada erro de OP-xxx precisa de condição (cobrada pelo `spec_check.py`). Os casos de erro viram cenários de teste.
