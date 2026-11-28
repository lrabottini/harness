# Severidade contextual

A ferramenta dá a severidade base. O risco real depende do contexto. A regra do harness: **o contexto pode elevar a severidade; só a triagem humana pode rebaixá-la, e só com prova.**

## Base
Escala da ferramenta, normalizada em `alta`, `media`, `baixa`, `critica` (ver `schema/security-rules.json`). Para dependência, a base vem do CVSS informado pelo advisory. CVSS v4.0 pode ser usado como referência, mas sozinho ignora a exposição.

## Escalonamento automático (sobe um nível)
- O arquivo ou a descrição toca componente sensível (autenticação, sessão, pagamento, cobrança, cliente, pedido, token), conforme a lista do schema.
- Os dados tratados são de classe pessoal ou sensível.
- A rota é pública ou não exige autenticação.

## Rebaixamento (somente por triagem)
- **Falso positivo com prova:** o caminho não é alcançável. A prova é um arquivo (teste, análise de fluxo, código de guarda) citado em `triagem.json`. Sem prova, o achado fica como estava.
- **Risco aceito:** decisão de quem é dono do risco, com prazo e motivo, registrada no registro. Não é rebaixamento: o achado continua aberto e é contado no G6.

## Por que o contexto manda
Uma injeção em rota pública de pagamento é mais grave que a mesma injeção numa rota interna sem dado. Um log com identificador de cliente é mais grave que um log de debug sem dado. A severidade da ferramenta não sabe disso.

## Registro
Cada VULN guarda a severidade base, a final e o motivo do escalonamento. A auditoria consegue ver quando e por que o número mudou.
