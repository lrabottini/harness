# Runbook — serviço de pedidos

## Deploy
Publicar pela pipeline. Verificar a versão em `/health` após o deploy.

## Rollback
Desligar a flag `novo_cancelamento`. Se a falha persistir, reverter o deploy para a versão anterior pela pipeline.

## Flags
`novo_cancelamento`: desligada por padrão. Ligar por etapas: equipe interna, depois 5% dos clientes, depois todos.

## Métricas
Taxa de cancelamentos por minuto (`pedidos_cancelamento_total`) e latência p95 (`pedidos_cancelamento_latencia_ms`).

## Alertas
Erro acima de 1% em 5 minutos aciona o on-call. Latência p95 acima de 800 ms por 10 minutos aciona o on-call.

## Diagnóstico
Verificar conexão com o banco pela variável `PEDIDOS_DB_URL` (sem expor o valor) e a taxa de erro por código `PED-409`.

## Dependências
Banco de pedidos. Provedor de e-mail transacional.

## Contatos
Time de pedidos, por canal de plantão. Escalonamento para o gerente de operações.
