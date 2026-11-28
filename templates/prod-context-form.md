# Contexto de produção — <feature>
**Respondido por:** · **Data:** · **Fonte de cada valor (painel, consulta, documento):**

<!-- Não cole senha, token, string de conexão nem dado de pessoas.
     Valores agregados e percentis apenas. Revisão obrigatória pelo security-testing. -->

- banco_sgbd: <motor e edição, ex.: SQL Server Enterprise>
- banco_versao: <versão exata>
- banco_replicas: <quantidade, tipo e atraso típico>
- banco_volume: <faixa de linhas nas tabelas envolvidas>
- pool_conexoes: <tamanho máximo configurado, sem credencial>
- runtime_versao: <versão em produção>
- nos_ou_instancias: <quantidade e recursos por nó>
- pico_historico_req_s: <p95 do último trimestre>
- limites_externos: <limites de taxa impostos por terceiros>
- autenticacao_tipo: <OIDC, mTLS, chave de API, etc., sem valor>
- observabilidade_existente: <ferramentas em produção>
- janela_de_manutencao: <horários permitidos>
