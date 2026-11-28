# Erros e logs

Erro e log são o que a equipe lê quando algo dá errado, muitas vezes sob pressão. Por isso o formato é padrão, previsível e sem dado pessoal.

## Modelo de erro na resposta (RFC 9457, Problem Details)
```json
{
  "type": "https://api.empresa.exemplo/erros/pedido-nao-cancelavel",
  "title": "Pedido não pode ser cancelado",
  "status": 409,
  "code": "PED-409",
  "detail": "O pedido está ENVIADO e a janela de 24 horas do boleto encerrou.",
  "instance": "/pedidos/P-101/cancelamento",
  "correlation_id": "7f3a9c2e"
}
```
- `code` é estável e documentado no contrato. Mudar o código é quebra (ver `contratos-e-compatibilidade.md`).
- `detail` explica a condição, sem detalhe interno: sem nome de tabela, classe, stack trace ou dado pessoal.
- `correlation_id` liga a resposta ao log.

## Níveis de log
| Nível | Uso |
|---|---|
| ERROR | Falha que exige ação ou que afeta resposta ao usuário |
| WARN | Situação anormal que o sistema contornou (retentativa, fallback) |
| INFO | Evento de negócio relevante (pedido cancelado) |
| DEBUG | Diagnóstico; desligado em produção por padrão |

## Log estruturado
- Formato chave-valor ou JSON, nunca texto livre sozinho.
- Campos mínimos: `timestamp`, `level`, `message`, `correlation_id`, `operation`, `code` (quando erro).
- Mensagem fixa e campos variáveis: `logger.info("pedido cancelado", pedido_id=...)`, não `f"pedido {x} cancelado por {y}"`.
- `print`, `console.log` e `Console.WriteLine` não entram em código de produção (o checador sinaliza).

## Dado pessoal em log
Proibido. Use ID opaco ou máscara. Se o campo é pessoal ou sensível na spec, o checador bloqueia a referência em log. O mascaramento é testado (ver `test-scenarios`, categoria `lgpd`).

## Captura de exceção
- Trate quando souber o que fazer; registre com contexto quando não souber; propague quando quem chama decide.
- Nunca `except: pass`. Nunca engolir sem registrar.
- Ao propagar, envolva com contexto (operação, identificador não pessoal) sem perder a causa original.
