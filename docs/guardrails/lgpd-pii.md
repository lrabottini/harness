# Guardrail LGPD / PII

> Referência operacional para devs e agentes. Não substitui parecer do DPO/jurídico.

## 1. Classificação de dados
| Classe | Exemplos | Regra |
|---|---|---|
| Pessoal | nome, CPF, RG, e-mail, telefone, endereço, IP, device ID, geolocalização, cookies identificadores | Minimizar; mascarar em logs; nunca em fixtures reais |
| Pessoal sensível (art. 5º, II) | saúde, biometria, genética, origem racial/étnica, religião, opinião política, filiação sindical, vida sexual | Base legal específica (art. 11); criptografia em repouso e campo; acesso restrito e auditado; aprovação do DPO |
| Criança/adolescente (art. 14) | qualquer dado de menor de 18 | Melhor interesse; consentimento específico do responsável; aprovação do DPO |
| Financeiro/credenciais | cartão (PAN/CVV), conta, senha, token | PCI-DSS: nunca armazenar CVV; tokenizar PAN; hash forte (argon2/bcrypt) para senha |
| Anonimizado | irreversível (não é pessoal) | Só se comprovadamente irreversível; pseudonimizado **continua** sendo pessoal |

## 2. Regras para o código
1. **Minimização:** colete só o necessário à finalidade declarada. Campo novo com PII exige justificativa em `06-lgpd.md`.
2. **Logs/telemetria/erros:** proibido logar PII; use mascaramento (`***.***.***-12`) ou ID opaco. Revise stack traces e payloads de erro.
3. **Criptografia:** TLS em trânsito; AES-256 (ou KMS) em repouso para sensíveis; chaves fora do código.
4. **Acesso:** menor privilégio, RBAC/ABAC, trilha de auditoria de leitura de dado sensível.
5. **Retenção:** todo dado pessoal tem prazo e rotina de descarte/anonimização testada.
6. **Direitos do titular (art. 18):** acesso, correção, anonimização/eliminação, portabilidade, revogação do consentimento — a feature não pode impedir o atendimento (soft delete não é eliminação).
7. **Compartilhamento/terceiros/IA:** nenhum dado pessoal enviado a terceiro, SaaS, LLM ou analytics sem contrato (operador), base legal e aprovação do DPO. Transferência internacional exige mecanismo do art. 33.
8. **Ambientes não produtivos:** proibido copiar dados de produção. Use dados sintéticos ou anonimizados por processo aprovado.
9. **Incidente:** suspeita de vazamento → pare, não apague evidências, acione o canal de segurança/DPO e a skill `incident-response` (prazo regulatório de comunicação à ANPD: tratar como urgente; a decisão é do DPO).

## 3. Dados sintéticos
- CPF/CNPJ de teste devem ser inválidos **ou** marcados com `harness:allow-synthetic` na mesma linha.
- E-mails apenas em domínios de `allowed_email_domains` (example.com etc.).
- Gere massa com faker/factories; nunca "anonimize na mão" um dump real.

## 4. Checklist de PR (copiado em `06-lgpd.md`)
- [ ] Inventário: quais dados pessoais a feature trata? (campo, origem, destino)
- [ ] Finalidade e base legal (arts. 7º/11) registradas
- [ ] Minimização e retenção definidas
- [ ] Logs/erros/telemetria sem PII
- [ ] Criptografia/controle de acesso/auditoria adequados à classe
- [ ] Direitos do titular atendíveis
- [ ] Terceiros/IA/transferência internacional avaliados
- [ ] RIPD/DPIA necessário? (alto risco, sensíveis, menores, larga escala) → acionar DPO
- [ ] Testes cobrem mascaramento, autorização e descarte
