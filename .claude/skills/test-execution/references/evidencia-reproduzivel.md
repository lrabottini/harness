# Evidência reproduzível

A evidência de execução serve para outra pessoa, ou para o próprio autor daqui a seis meses, reproduzir o resultado. Se não reproduz, não é prova.

## O que registrar (`execucao.md`, modelo em `templates/execucao.md`)
- **Comando exato**, copiável, sem variáveis que não estejam no próprio registro.
- **Commit** (hash completo ou de 7 caracteres, sem branch: a branch muda).
- **Runtime e dependências:** versão do interpretador ou SDK, hash do lockfile.
- **Ambiente:** paridade, CI, local; versão do banco ou do serviço.
- **Dados:** sintéticos, com o volume e o gerador (ex.: seed do gerador).
- **Ordem e seed:** fixa ou aleatória, com o número da seed.
- **Etapa:** commit, pr, merge, noturno ou release.
- **Data.**

## O que não registrar
Segredo, string de conexão, valor de credencial, dado pessoal real. A evidência é versionada e pode ser lida por quem não deveria ver o dado.

## Como reproduzir
Qualquer pessoa com o commit e o lockfile deve conseguir refazer o comando e obter o mesmo resultado, ou um resultado explicado (instabilidade registrada).
