# Testes de integração com containers efêmeros

Teste de integração com o banco ou o broker reais é o único que pega diferenças de dialeto SQL, de transação e de isolamento. O custo histórico era a infraestrutura compartilhada, lenta e frágil. Containers efêmeros (Testcontainers e equivalentes) resolvem isso: cada execução sobe a dependência real, isolada, e a descarta.

## Princípios
- **Dependência real, não simulada**, quando o comportamento depende do dialeto ou do isolamento (dublê não reproduz deadlock nem índice único).
- **Isolamento por teste**: cada teste começa com dados próprios; limpar é parte do teste, não do acaso.
- **Versão fixada**: a imagem tem tag exata, registrada na evidência.
- **Dados sintéticos**: nunca copiar dado de produção para o container.

## Organização
Testes de integração ficam em `tests/integracao/`, separados dos unitários, e rodam na etapa certa (ver `execucao-por-nivel.md`). Tempo de subida é medido; se for alto, reuse o container por classe de teste, sem compartilhar estado entre testes.

## Armadilhas
- Container compartilhado entre testes sem limpeza: a ordem vira causa de falha (flakiness).
- Teste de integração que depende de rede externa: falha por motivo que não é do código.
- Imagem `latest`: o teste muda sem mudança no código.

## Verificação
A evidência registra a imagem, a versão e o tempo de subida. O `tests_check.py` confere que teste de integração não usa dublê de banco, conforme a regra da skill.
