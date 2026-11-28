# Casos de abuso como código

Um caso de abuso é um teste que tenta quebrar uma proteção. Se a proteção existe, o caso passa. Se o caso falha, há vulnerabilidade confirmada. Por isso o caso é escrito para **provar a recusa**, não para provar o sucesso.

## Fluxo com a test-implementation
1. **security-testing** gera `evidence/seguranca/catalogo.md` a partir da spec e do modelo de ameaças. Cada caso tem ID SEC-xxx, origem, resultado esperado (nega, permite, nao-vaza, presente) e mapeamentos.
2. **test-implementation** escreve o teste em `tests/seguranca/` com o SEC-xxx no nome (ou no comentário). A implementação segue o padrão do repositório.
3. **test-execution** roda a suíte e gera o JUnit XML. Caso de abuso falho aparece como falha.
4. **security-testing** lê o JUnit com `sec_run.py`, confirma a vulnerabilidade e abre a VULN-NNN com o dono.

## Regras de escrita
- O teste de abuso **falha** quando a proteção não se sustenta. Escreva a asserção sobre a recusa: status 403 ou 404, valor sem alteração, campo ausente no log.
- Nunca asserte apenas o sucesso do caso positivo como se fosse prova de segurança.
- Para autorização, cubra os dois lados: o permitido (teste de não-falso-negativo) e o negado (o abuso).
- Dados sintéticos, sem identidade real. Recusa não pode vazar a existência do recurso (mesma resposta para inexistente e alheio).

## Gerar, não copiar
O catálogo é gerado a partir da matriz de autorização. Se a matriz mudou e o catálogo não foi regerado, o checador não vê o caso novo. A regeneração é parte do fluxo, não opcional.
