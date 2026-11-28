# Verificação automática da documentação

Documentação que não é verificada apodrece. Os itens verificáveis são checados pelo `docs_check.py`; o restante é revisado por pessoa.

## Verificado automaticamente
| Item | Como |
|---|---|
| Seções obrigatórias do resumo e do runbook | Presença e conteúdo mínimo |
| Flags citadas existem no código | Busca no código-fonte |
| Variáveis lidas estão documentadas | Regex sobre padrões de leitura de ambiente, por linguagem |
| Segredo em `.env.example` | Nome com padrão de segredo e valor preenchido |
| Operações da spec estão no contrato | Identificador presente nos arquivos de contrato |
| Links locais existem | Caminho relativo resolvido |
| Diagramas fecham | Número par de marcadores de bloco |
| PII e segredo nos documentos | Scanner da harness |
| Datas relativas | Palavras como "amanhã" e "semana que vem" |
| Changelog com Unreleased e feature | Seção e ticket presentes |

## Revisão humana
Clareza, tom, adequação ao leitor, exatidão do benefício descrito e completude da explicação. O teste de leitura (suporte consegue responder ao cliente?) é humano.
