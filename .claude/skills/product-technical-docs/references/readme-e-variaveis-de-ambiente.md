# README e variáveis de ambiente

## README
Primeiro documento que o desenvolvedor novo lê. Seções: o que é, como rodar em cinco minutos, comandos, variáveis de ambiente, estrutura de pastas, como testar, onde está a documentação.

## Variáveis de ambiente (12 fatores)
Adam Wiggins, no manifesto de 12 fatores, define configuração como variável de ambiente, separada do código. Para documentar cada variável: nome exato, propósito, formato, valor padrão, se é segredo, e onde o valor é obtido (secret manager, não o repositório).

## Regras do harness
- `.env.example` tem nomes, nunca valores de segredo. `docs_check.py` bloqueia valor em nome que parece segredo.
- Toda variável lida no código está documentada. A verificação é automática.
- Segredo nunca aparece em exemplo de comando, nem mascarado com dicas do valor.
