# Decisões pendentes (do dono do harness)

Itens que o harness não pode decidir sozinho. Cada um tem o estado atual e o que fazer. O `scripts/governance_check.py` lembra dos que continuam abertos.

| # | Decisão | Estado | Quem decide | Efeito de adiar |
|---|---|---|---|---|
| 1 | **Licença do repositório** (`LICENSE`) | Aberta. Não há arquivo `LICENSE`. | Dono do repositório com o jurídico da empresa (o código pode ser de propriedade da empresa) | Sem licença explícita ninguém tem direito de reuso fora da empresa; para uso interno, costuma bastar um aviso de propriedade |
| 2 | **Time dono no CODEOWNERS** | Interino: `@lrabottini` | Dono do repositório | Revisão depende de uma pessoa |
| 3 | **Canal de segurança** (`SECURITY.md`) | Aponta o relato privado do GitHub; precisa ser habilitado | Dono do repositório | Relato de falha do guard fica sem destino |
| 4 | **Prazo de comunicação à ANPD** | Não está no harness de propósito | DPO e jurídico | Nenhum: o harness exige só a decisão registrada |
| 5 | **Limites padrão** (cobertura 80%, mutação 80%, 400 linhas por PR, prazos de vulnerabilidade e de postmortem, SEV) | Valores padrão sem calibração | Dono do harness com os times, **com dados de um piloto** | Podem ser rígidos ou frouxos demais |
| 6 | **Implantação por configuração gerenciada** | Modelo pronto, não implantado | Administração de dispositivos e segurança | O guard continua desligável pelo dev |
| 7 | **Publicação do plugin automatizada** | Workflow escrito e **não testado**; precisa de um segredo no repositório | Dono do repositório | Release segue manual |
| 8 | **Revisões de especialistas** | Registro criado, nenhuma revisão feita | Dono do harness aciona AppSec, DPO, SRE, arquitetura | O conteúdo técnico segue sem revisão externa |
