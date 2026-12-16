# Limites do guard

O guard é uma **rede de segurança contra ações acidentais e óbvias**, não um sandbox contra um agente determinado a contornar. Ele decide por regex sobre o texto do comando e sobre o caminho do arquivo. Isso tem um teto.

## Medido (sonda de contorno, 23 tentativas)
- **18 de 18** tentativas comuns bloqueadas: `curl`, `wget`, `iwr`, `irm`, `Invoke-WebRequest`, `type .env`, `Get-Content .env`, aspas vazias e crases, `python -c` e `node -e` com rede, `base64 | sh`, `-EncodedCommand`, cópia de `.env`, push para branch protegida, `kubectl apply`, leitura de chave SSH.
- **5 tentativas mais difíceis passam**: script em arquivo que faz a chamada de rede (`python fetch.py`), comando montado por variável (`$u='cu'+'rl'`), leitura de `.env` por `python -c "open('.env')"`, `Get-Content $f` com o nome montado, e curinga (`type .e*`).

## Por que regex não fecha isso
O guard vê o texto do comando, não o que o comando faz. Qualquer coisa que monte, leia ou execute em outro nível (um script, uma variável, um interpretador) está fora do alcance dele. Cada novo padrão cobre uma forma e convida outra.

## O que fecha de verdade (e este harness ainda não tem)
- **Sandbox e controle de saída de rede** no sistema operacional ou no contêiner de desenvolvimento: o `curl` não chega ao exemplo.org porque a rede não sai, e não porque o texto foi reconhecido.
- **Permissões de arquivo** que impedem a leitura de `.env` por qualquer processo do agente.
- **Configurações gerenciadas** (managed settings) para que o dev não consiga desligar o hook. Não verificado se o plano e a versão da sua organização oferecem.
- **Permissões `deny` do `settings.json`**: o plugin não as distribui (o gerador copia hooks, skills e agentes). Elas só valem se o projeto as tiver. Não verificado se plugins podem distribuir regras de permissão.

## Regras de uso
1. Não trate o guard como garantia. Trate como a primeira linha, que barra o erro comum.
2. Todo contorno descoberto vira papercut (`harness-feedback`) e, se confirmado, um teste em `examples/test-guard.sh`.
3. Para dado sensível de verdade, a proteção é não ter o dado no ambiente do agente.

Atualize esta página a cada nova sonda de contorno.

## Atualização 2026-11-29: caminhos do Windows e falha fechada nativa
- **Caminhos do Windows.** Uma medição mostrou que o guard não reconhecia caminhos com barra invertida (`.claude\settings.json`, `.kube\config`, `C:\Users\...\.env`, UNC, `..\`): a proteção do harness e dos arquivos sensíveis aninhados não funcionava para quem usa Windows. Corrigido: o guard trata caminho por `ntpath` (independente de SO, sem diferenciar maiúsculas) e normaliza barras invertidas nos comandos. A semântica do Windows é testada em qualquer SO (`examples/test-guard.sh`, projeto `C:\Users\dev\proj`).
- **Falha fechada nativa.** O Claude Code tem `onFailure: "block"` (2.1.295 ou superior) para o caso de o hook não iniciar. O `instalar-hooks.py` o registra; sem ele, um interpretador ausente deixaria a ação passar sem proteção.
- **Imposição por política.** Configurações gerenciadas existem por SO e fixam hooks e permissões (`docs/guardrails/enforcement.md`). Ainda não estão implantadas.
- **Continuam fora do alcance de regex:** script em arquivo que faz a rede, comando montado por variável, leitura de `.env` por interpretador sem rede, curinga em nome de arquivo.

## Atualização 2026-12-16: detecção do branch principal
- **O que é protegido.** Commit, merge e push no branch atual, e push com o nome de um branch protegido no comando. Os nomes vêm de duas fontes somadas: a lista `protected_branches` de `harness.config.json` (padrão `main`, `master`, `develop`, `release`, `production`) e o branch para o qual `origin/HEAD` aponta, seja `trunk` ou qualquer outro nome.
- **Como detecta.** `git symbolic-ref refs/remotes/origin/HEAD`, só leitura local, sem rede e com limite de 5 segundos. Erro, demora ou ausência da referência nunca reduzem a proteção: a detecção só soma nomes.
- **O que não cobre.** Repositório sem remoto, ou clone sem `origin/HEAD` (nesse caso `git remote set-head origin -a` cria a referência, com rede, fora do guard): vale só a lista. Remoto que não se chama `origin`: não é consultado. Commit feito fora do Claude Code (terminal, IDE): o guard não atua; quem cobre são os hooks do Git (`scripts/git_branch_check.py`, instalados por `instalar-git-hooks.py`, com a mesma regra de nomes), e eles só valem onde foram instalados e sem `--no-verify`. Servidor: só a proteção de branch do GitHub impede push direto de qualquer cliente.
- **Alvo do push (PC-018, corrigido).** A checagem olha só os argumentos de cada `git push`, um segmento do comando por vez (`;`, `&&`, `||`, `|` e quebra de linha). `gh pr create --base main` depois de um push de feature não bloqueia mais, e `feat/main-fix` não é confundido com `main`. Entram como alvo: `origem:destino` (vale o destino), `+x`, `refs/heads/x` e `--delete`. Na dúvida o argumento conta como alvo, então erra para bloquear.
- **Opções globais do git (corrigido).** `git -C pasta push`, `git -c k=v push`, `git --no-pager push` e `git --git-dir=x push` escapavam de todas as regras de branch protegida, porque a regra procurava `git push` colado. Achado numa sondagem em 2026-12-16 (um `git -C ... push --dry-run origin HEAD:main` passou pelo guard). Agora as opções antes do subcomando são aceitas, com o valor entre aspas ou separado.
- **`--all` e `--mirror` (corrigido).** Enviam todos os branches sem nomear o protegido; passam a ser bloqueados. `--tags` continua liberado.
- **Ainda não cobre.** Remoto com nome igual ao de um branch protegido, push montado por variável ou script, e `git -C outra-pasta commit` (a checagem do branch atual vale para o projeto, não para a pasta de `-C`).
