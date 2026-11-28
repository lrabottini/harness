# Ferramentas e automação

A máquina cobre o repetível; a pessoa cobre o que exige julgamento. A revisão humana não é substituída por ferramenta, mas não deve gastar atenção com o que a ferramenta pega.

## O que automatizar
| Verificação | Ferramenta | Por que |
|---|---|---|
| Estilo e formatação | Prettier, Black, dotnet format, gofmt | Tira estilo da revisão |
| Lint e padrões | ESLint, Ruff, Roslyn analyzers, PMD, Checkstyle | Pega antipadrões conhecidos |
| Segurança estática | Semgrep, CodeQL, SonarQube | Pega injeção, segredo, uso inseguro |
| Comentários automáticos no PR | reviewdog, Danger.js | Leva o achado da ferramenta para o diff |
| Regras de processo | Danger.js, GitHub Actions, GitLab rules | Tamanho, descrição, rótulo, testes no diff |
| Proteção de branch | Branch protection, CODEOWNERS | Revisão obrigatória por dono |
| Pré-triagem de diff | review_check.py desta skill | Anti-gaming, padrões e cadência antes da revisão humana |

## O que não automatizar
Design, nomes que dependem de domínio, se a solução é a certa, se o teste prova a regra, e se a mudança faz sentido para o negócio.

## Relação com o gate
O gate roda antes da revisão e é a fonte da execução (execucao.md). A revisão não repete o que o gate já prova, mas confere que o gate não foi enfraquecido.
