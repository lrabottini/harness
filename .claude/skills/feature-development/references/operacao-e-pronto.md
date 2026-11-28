# Pronto para operação

Código que passa nos testes não está pronto para produção. Pronto é quando alguém consegue operá-lo, observá-lo e revertê-lo sem falar com quem escreveu.

## Checklist de prontidão operacional
- [ ] **Observabilidade:** logs estruturados nos pontos da spec, métricas RED por operação, traces com correlation ID.
- [ ] **Alertas:** pelo menos um alerta ligado ao SLO da operação, com limiar e destinatário.
- [ ] **Painel:** o que está acontecendo, em uma tela.
- [ ] **Runbook:** o que fazer quando alerta dispara: diagnóstico em três passos, como desligar a flag, quem acionar.
- [ ] **Rollback:** passo a passo, com tempo estimado, validado em paridade. Para migração, ver `migracoes-expand-contract.md`.
- [ ] **Flag ou kill switch** para mudança de comportamento (ver `flags-e-rollout.md`).
- [ ] **Capacidade:** o pico do QAS coberto (ver `solution-architecture`), com margem.
- [ ] **Configuração:** variáveis de ambiente documentadas (nomes, nunca valores); segredos pelo secret manager.
- [ ] **Dependências:** versões fixadas, licença e CVE checadas (ver `security-testing`).
- [ ] **Documentação:** release notes e runbook atualizados (ver `product-technical-docs`).

## Entrega com o time de operação
Antes da primeira ligação em produção, uma pessoa que não escreveu o código lê o runbook e executa o rollback em paridade. Se ela precisar perguntar algo, o runbook está incompleto.
