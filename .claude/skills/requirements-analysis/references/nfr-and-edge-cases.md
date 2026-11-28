# Qualidades não funcionais e casos de borda

## Qualidades (ISO/IEC 25010 + operação e privacidade)

| Categoria (no schema) | Perguntas que cobrem | Forma de métrica |
|---|---|---|
| desempenho | Tempo de resposta, vazão, uso de recursos | p95 ≤ 800 ms com 200 req/s |
| disponibilidade | Janela, tolerância a falha, recuperação | 99,9% mensal, RTO 30 min, RPO 5 min |
| segurança | Autenticação, autorização, auditoria, abuso | MFA obrigatório para perfil X; log de auditoria de toda alteração |
| privacidade | Retenção, consentimento, mascaramento, direitos do titular | Retenção de 5 anos; CPF mascarado em logs; exclusão em até 15 dias |
| acessibilidade | Padrão, leitores de tela, contraste | WCAG 2.2 AA |
| observabilidade | Logs, métricas, alertas, SLO | Alerta se taxa de erro > 1% por 5 min |
| compatibilidade | Navegadores, versões de API, dados legados | Suporte às duas últimas versões do contrato |
| capacidade | Volume atual e crescimento | 2 M pedidos/mês, +30% ao ano |

Categoria que não se aplica: registre em `Qualidades não aplicáveis` com justificativa. O `gap_check.py` pergunta pelas que não aparecem nem lá.

## Casos de borda a perguntar para cada requisito funcional

Entrada inválida, ausente ou excessiva · limites (mínimo, máximo, zero, vazio) · duplicidade e idempotência · concorrência (duas ações ao mesmo tempo) · falha ou lentidão de dependência · reprocessamento e retentativa · fuso horário e horário de verão · moeda, arredondamento e casas decimais · idioma e formato · permissões por perfil e entre clientes (multi-tenant) · estado intermediário e cancelamento no meio · migração de dados existentes · reversão (rollback).

## Gatilhos de privacidade (acione `lgpd-privacy-review`)

CPF, CNPJ, RG, e-mail, telefone, endereço, data de nascimento, localização, IP, identificadores de dispositivo, cartão, conta bancária, salário, foto, biometria, saúde, dados de menores, opinião política, religião, origem racial. Também: qualquer envio de dado a terceiro, analytics ou modelo de IA; exportações; novos logs com payload; mudança de retenção.
Na dúvida se o dado é pessoal, trate como pessoal e pergunte ao DPO.
