# SBOM e proveniência da cadeia de suprimentos

## SBOM (lista de materiais de software)
Inventário de componentes do artefato, com nome, versão, licença e origem. Formato padrão: CycloneDX (OWASP) ou SPDX. Obrigatório no G6 quando o projeto tem dependências.

Gerar com Syft (`syft dir:. -o cyclonedx-json`) ou ferramenta equivalente do ecossistema. O arquivo vai para `evidence/seguranca/sbom.json` e é versionado com o commit.

## Por que importa
Quando surge uma vulnerabilidade em biblioteca, o SBOM responde em minutos: esse artefato usa essa versão? Sem ele, a resposta é uma busca manual em todos os projetos.

## Proveniência (SLSA)
Proveniência é a prova de onde o artefato veio: qual commit, qual pipeline, qual ambiente. O SLSA (OpenSSF) define níveis de confiança crescentes. Para este harness, o mínimo é: artefato gerado pelo CI a partir de commit registrado, e pacote novo verificado (origem do fabricante, licença, histórico de manutenção).

## Typosquatting e pacote novo
Pacote novo ou com nome parecido com um conhecido exige checagem antes de entrar: editor, número de downloads, data de criação, repositório de origem. Dependência nova exige aprovação (ver `feature-development`, AR de dependência).

## Versões fixadas
Lockfile versionado. Faixa de versão (`^`, `~`, `>=`) em dependência de produção exige justificativa escrita.
