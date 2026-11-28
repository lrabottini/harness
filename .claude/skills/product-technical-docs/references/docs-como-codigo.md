# Documentação como código (docs-as-code)

A documentação vive no repositório, é revisada no PR e publicada pela mesma pipeline do código. Três consequências práticas:

1. **Mudança de comportamento sem documentação é PR incompleto.** O checklist do PR cobra o resumo, o changelog e o runbook quando houver operação.
2. **Documentação é testável.** Links, comandos, nomes de flags e variáveis são verificados contra o código pelo `docs_check.py`.
3. **Versão da documentação segue a versão do código.** Uma documentação de v2 não descreve o comportamento de v1.

Referências: Write the Docs (comunidade), *Docs for Developers* (Jen Lambert e colegas, 2021).
