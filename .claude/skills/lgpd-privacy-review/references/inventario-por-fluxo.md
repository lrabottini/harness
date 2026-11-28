# Inventário por fluxo, com cópias

Inventário por campo diz **o que** é dado pessoal. Inventário por fluxo diz **por onde** ele anda. Retenção falha nos lugares por onde o dado passa e ninguém mapeou: log, backup, fila, réplica, cache, analytics, terceiro, modelo de IA.

## Três tabelas, uma verdade
1. **Campo:** classe, finalidade, base legal, retenção (o prazo do dado).
2. **Fluxo:** origem, destino, se cruza fronteira de confiança, controle.
3. **Cópia:** cada lugar onde o campo está, com retenção própria, mecanismo de eliminação e teste.

A regra: a retenção de cada cópia não pode ser maior que a do campo. Cópia que guarda mais mantém o dado depois do prazo.

## Como mapear cópias
- Pergunte para cada campo: onde ele é gravado, lido, copiado, enviado, logado, exportado, cacheado, replicado, backupeado, analisado, usado em treino.
- Use o diagrama de fluxo de dados da arquitetura (solution-architecture) como ponto de partida, e complete com o código (grep por nome do campo nos repositórios de log, filas e integrações).
- Cada cópia nova que aparece na implementação é um gatilho para atualizar a seção (ver `retencao-verificavel.md`).

## Fronteira de confiança
Fluxo que cruza fronteira (cliente para servidor, serviço para terceiro, região para outra) exige controle explícito: TLS, contrato de operador, limite de dados enviados, e mascaramento quando possível.

## Ferramentas de descoberta
Scanner de PII da harness (`scanner.py`) no código e nos testes; Microsoft Presidio ou equivalente para descobrir campos em bancos e logs; catálogo de dados (OpenMetadata, DataHub) quando o projeto tem um.
