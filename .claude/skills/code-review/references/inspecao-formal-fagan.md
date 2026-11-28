# Inspeção formal (Fagan) e quando usar

Michael Fagan (IBM, 1976) formalizou a inspeção: papéis definidos, pauta, checklist, registro de defeitos e medição. É pesada, e cabe em mudanças críticas.

## Quando usar inspeção formal
- Mudança de contrato público ou de dado pessoal sensível.
- Migração destrutiva ou mudança de algoritmo financeiro.
- Módulo de risco 9 nos cenários.

## Papéis
Moderador (conduz e cobra a pauta), autor (lê e responde, não defende), revisores (cada um com um ângulo: contrato, segurança, desempenho), escriba (registra defeitos com rótulo e origem).

## Processo
1. Preparação individual (cada revisor lê antes, com checklist).
2. Reunião curta (até 90 minutos), com foco em defeito, não em solução.
3. Registro de defeitos com categoria e fase de origem.
4. Retrabalho do autor e verificação do moderador.
5. Medição: defeitos por página ou linha revisada, defeitos encontrados por hora.

Wiegers (*Peer Reviews in Software*) descreve a variação leve: revisão por pares com o mesmo registro, sem a reunião.
