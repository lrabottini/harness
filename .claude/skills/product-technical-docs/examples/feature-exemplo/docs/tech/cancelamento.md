# Cancelamento — visão técnica

O fluxo de decisão está em `src/pedidos/cancelamento.py`. Contrato publicado em `docs/specs/TKT-1-demo/contracts/openapi.yaml`.

```mermaid
flowchart LR
  A[Cliente] --> B[cancelar]
  B --> C{pode_cancelar}
  C -->|sim| D[Pedido CANCELADO]
  C -->|não| E[PED-409]
```

Variáveis de ambiente: ver `README.md`. Resumo de produto: `../specs/TKT-1-demo/product.md`.
