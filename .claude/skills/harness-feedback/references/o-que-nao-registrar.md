# O que não registrar

Papercuts são arquivos versionados, lidos por todo o time e, no plugin, copiados para outros repositórios. Por isso há limites.

## Nunca
- **Segredos:** chaves, tokens, senhas, strings de conexão. Descreva o tipo e o lugar ("chave de API em Config.cs:7"), nunca o valor.
- **Dados pessoais:** CPF, e-mail real, telefone, nome de cliente. Use dado sintético ou `[removido]`.
- **Conteúdo do prompt ou da conversa:** o papercut descreve o comportamento do harness, não o que o usuário pediu.
- **Conteúdo de arquivo do projeto:** cite arquivo e linha, não o trecho.

O `papercut_new.py` recusa o registro quando encontra segredo ou dado pessoal, sem repetir o valor encontrado, e o `papercut_check.py` bloqueia se algum chegar ao arquivo por outro caminho. Segredo que já foi commitado exige rotação, não só remoção do arquivo.

## Fora do escopo
- Preferência de estilo ou de nomes.
- Dúvida de uso que a documentação já responde: o caminho é a documentação, não o papercut.
- Defeito do projeto do time (não do harness): vai para o backlog do projeto.
- Avaliação de pessoas: papercut descreve o harness, nunca quem o usou.

## Quando há dúvida
Registre sem o detalhe sensível e diga na `evidencia` onde o dono pode reproduzir com dado sintético.
