# Política de segurança do harness

O harness protege o trabalho com agentes: o guard, os verificadores e os guardrails. Por isso uma falha nele importa mais do que uma falha de funcionalidade.

## O que reportar
- **Contorno do guard** que passa por uma ação que o `CLAUDE.md` ou os guardrails proíbem (leitura de segredo, rede para domínio não permitido, escrita no próprio harness, operação em produção).
- **Falha que deixa o guard inativo** sem aviso (por exemplo, uma configuração que o desliga em silêncio).
- **Segredo ou dado pessoal** que o harness grave, registre ou exponha.
- **Cadeia de suprimento**: o instalador, o gerador de plugin ou o workflow de release executando algo inesperado.

## Como reportar
Use o **relato privado de vulnerabilidade do GitHub** deste repositório (aba *Security*, *Report a vulnerability*). O dono do repositório precisa habilitá-lo em *Settings → Code security*. Não abra issue pública nem PR com o contorno: ele serviria de roteiro. Se o relato privado não estiver habilitado, procure o dono pelo canal interno da empresa (ver `docs/decisoes-pendentes.md`, item "Canal de segurança").

## O que já é limite conhecido
O guard decide por regex sobre o texto do comando e não é um sandbox. Os contornos estruturais conhecidos estão em `docs/guardrails/limites-do-guard.md` e não precisam de relato. **Contornos novos são bem-vindos**: depois de corrigido, cada um vira um caso de teste em `examples/test-guard.sh`.

## Expectativa de resposta
Reconhecimento em até 5 dias úteis; correção ou decisão documentada em até 30 dias, conforme a gravidade. Metas, não garantias contratuais.

## Versões suportadas
A versão mais recente do plugin e da fonte. Quem usa versão anterior deve atualizar (`docs/instalacao.md`).
