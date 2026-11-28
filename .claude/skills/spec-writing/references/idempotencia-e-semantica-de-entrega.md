# Idempotência e semântica de entrega

Em sistemas distribuídos, uma requisição pode chegar mais de uma vez: o cliente faz retentativa após timeout, a mensagem é reenviada pelo broker, o usuário clica duas vezes. A especificação precisa dizer o que acontece nesse caso.

## Garantias de entrega
- **No máximo uma vez (at-most-once):** pode perder, nunca duplica. Aceitável para telemetria.
- **Pelo menos uma vez (at-least-once):** nunca perde, pode duplicar. É o padrão da maioria dos brokers. Exige consumidor idempotente.
- **Exatamente uma vez:** na prática, é at-least-once combinado com idempotência no efeito. Kleppmann (*Designing Data-Intensive Applications*) mostra que a versão "exatamente uma vez" de ponta a ponta exige desenho explícito.

## Idempotência
Operação é idempotente quando repetir a mesma chamada produz o mesmo efeito que uma chamada. Cancelar um pedido já cancelado deve devolver o mesmo resultado, sem novo estorno.

Na especificação, cada OP-xxx declara:
- se é idempotente, e por qual chave (identificador do pedido, chave de idempotência informada pelo cliente);
- o que a repetição retorna (mesmo resultado, ou erro específico);
- o prazo em que a chave é lembrada.

## Ordenação
Mensagens fora de ordem são normais. A especificação declara se a ordem importa e, se importa, qual regra vale quando chega fora de ordem (esperar, rejeitar, reconciliar).

## Armadilhas
- Declarar "exatamente uma vez" sem explicar como.
- Idempotência só na interface, sem cobrir a fila.
- Chave de idempotência que expira antes da retentativa mais longa.

## Verificação
Os cenários de duplicidade e de ordem são obrigatórios na matriz de cenários (test-scenarios). O `scenarios_check.py` cobra a presença desses casos para MSG e OP.
