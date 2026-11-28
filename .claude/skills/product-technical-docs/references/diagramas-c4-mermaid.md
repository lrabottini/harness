# Diagramas: C4 e Mermaid

Simon Brown propôs o modelo C4 para diagramas de arquitetura em quatro níveis de zoom: contexto (sistema e atores), contêineres (aplicações e bancos), componentes (módulos dentro de um contêiner) e código. Cada nível responde uma pergunta diferente.

## Mermaid como formato versionável
Diagrama em texto (Mermaid) é versionado, revisado em PR e não fica desatualizado em uma imagem solta. O harness usa Mermaid nos documentos técnicos.

## Regras
- Um diagrama por pergunta. Diagrama que responde tudo não responde nada.
- Bloco fechado: ` ```mermaid ` abre e ` ``` ` fecha. O `docs_check.py` confere.
- Nomes de componentes iguais aos do código e da arquitetura.
- Legenda quando há convenção (cor, linha tracejada).

Referências: C4 model (Simon Brown), arc42 (Gernot Starke e Peter Hruschka) para a estrutura da documentação de arquitetura.
