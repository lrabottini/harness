# Bisect: achar o commit que introduziu a regressão

Quando um teste passava e agora falha, sem causa aparente, `git bisect` faz busca binária pelo histórico. Com N commits entre o verde e o vermelho, são cerca de log2(N) execuções.

## Procedimento
```bash
git bisect start
git bisect bad <commit-vermelho>
git bisect good <commit-verde>
git bisect run <comando-do-teste>
git bisect reset
```

O comando do teste deve sair com 0 para verde e diferente de 0 para vermelho. Para o teste específico:
```bash
git bisect run dotnet test --filter "FullyQualifiedName~test_transicao"
```

## Regras
- **O teste precisa ser determinístico** entre commits. Se o teste é instável, o bisect aponta um commit aleatório. Rode a reprodução (`repeat_runs.py`) antes.
- **Commits que não compilam** são pulados com `git bisect skip`, e o bisect registra a limitação.
- **Registre o resultado** em `evidence/bisect.md` com `commit_culpado: <hash>` e a mensagem do commit. O checador exige isso quando o arquivo existe.
- **O commit culpado não é o responsável.** Ele mostra onde a mudança entrou; a análise de causa raiz diz por quê.

## Quando usar
Regressão sem causa aparente, em teste que passou na última versão conhecida. Não use para falha nova em código recém-escrito: nesse caso o diff da fatia já mostra.
