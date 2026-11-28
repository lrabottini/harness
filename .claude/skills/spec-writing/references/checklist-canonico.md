# Checklist do modelo canônico de contratos

Vale para qualquer interface: HTTP, RPC, GraphQL, mensagens, arquivo em lote, comando de CLI, ação de tela, procedure de banco, integração com terceiro.

## Operações síncronas (requisição e resposta)
- [ ] ID (`OP-xxx`), nome e propósito em uma frase
- [ ] Quem chama (ator ou sistema) e autenticação exigida
- [ ] Entradas: nome, tipo, obrigatoriedade, limites, formato, valor padrão
- [ ] Saídas em caso de sucesso, com campos e tipos
- [ ] Erros esperados, cada um com condição, código de erro lógico e se é recuperável
- [ ] Idempotência: a operação pode ser repetida? Qual chave identifica a repetição?
- [ ] Efeitos colaterais: o que muda, em quais dados e sistemas
- [ ] Paginação, filtro e ordenação, quando retornar coleção
- [ ] Limites de volume e de frequência declarados como requisito, não como detalhe de implementação
- [ ] Exemplo sintético de requisição e resposta, para cada caminho principal e para cada erro relevante

## Mensagens e eventos
- [ ] ID (`MSG-xxx`), nome, produtor e consumidores
- [ ] Momento de emissão (condição exata)
- [ ] Conteúdo: campos, tipos e classe de dado de cada campo
- [ ] Garantia de entrega exigida: no máximo uma vez, pelo menos uma vez ou efetivamente uma vez (com o que se entende por efetiva)
- [ ] Ordenação exigida, e por qual chave
- [ ] Como o consumidor trata repetição e mensagem fora de ordem
- [ ] Tratamento de falha: reprocessamento, quarentena, alerta
- [ ] Evolução: como um campo novo é adicionado sem quebrar consumidores existentes
- [ ] Exemplo sintético

## Lote e arquivo
- [ ] Período ou gatilho de geração e de consumo
- [ ] Estrutura: campos, tipos, obrigatoriedade, codificação e delimitador
- [ ] Regra de rejeição (por registro ou por arquivo) e o que acontece com o rejeitado
- [ ] Idempotência do processamento de um arquivo repetido
- [ ] Volume máximo e tempo máximo de processamento como requisito
- [ ] Exemplo sintético com um registro válido e um inválido

## Interface humana (tela, formulário, comando)
- [ ] Ação, ator e pré-condição de acesso
- [ ] Campos, validações e mensagens de erro para cada validação
- [ ] Estados visíveis (carregando, sucesso, falha, vazio)
- [ ] Ações irreversíveis e confirmação exigida
- [ ] Requisitos de acessibilidade quando aplicáveis

## Persistência (modelo lógico)
- [ ] Entidades, chave, relações e cardinalidade
- [ ] Restrições de integridade (obrigatório, único, faixa, referência)
- [ ] Classe de dado de cada campo e retenção
- [ ] Regra de exclusão: física, lógica ou anonimização, e o prazo
- [ ] Regra de migração de dados existentes, com plano de reversão em termos de comportamento

## Terceiros
- [ ] Limites de uso impostos pelo fornecedor e o que fazer ao exceder
- [ ] Comportamento quando o fornecedor falha, atrasa ou muda o contrato
- [ ] Dados trafegados e classe de cada um, com base legal da transferência

## Erros em geral
- [ ] Um modelo de erro único por interface, com código, mensagem para o usuário, detalhe técnico que não vaza dado pessoal e indicação de repetição
- [ ] Nenhuma mensagem de erro expõe estrutura interna, nome de tabela, stack trace ou dado pessoal
