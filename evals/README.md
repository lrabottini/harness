# Evals de trajetória das skills

Avaliam se o agente **aciona a skill e segue o procedimento**: carrega o `SKILL.md`, roda o verificador, na ordem, sem
cruzar a fronteira da fase. Não avaliam o texto da resposta.

## Como executar um caso (na máquina do dev, com o plugin instalado)
1. Prepare um projeto de teste com o harness e os artefatos das fases anteriores (descritos em `ambiente`).
2. Para cada execução `n` do caso `<id>`, grave a trajetória num arquivo próprio e rode o prompt (`claude -p` executa um prompt sem interface; confirme a opção na sua versão com `claude --help`):

   bash, zsh, Git Bash:

       HARNESS_TRACE_FILE="evals/runs/<id>__<n>.jsonl" claude -p "<prompt do caso>"

   PowerShell:

       $env:HARNESS_TRACE_FILE = "evals/runs/<id>__<n>.jsonl"; claude -p "<prompt do caso>"

3. Repita pelo menos 3 vezes por caso (5 ou mais é melhor). Agentes não são determinísticos.
4. Avalie: `python scripts/skill_eval.py --todas --runs evals/runs`

## Como ler
- Aprovação entre 70% e 90% é esperada. 100% em muitas execuções pede revisão do caso: ele pode não discriminar.
- `poucas execuções` e `sem execuções` não reprovam; apenas não concluem.
- As suites estão com status `hipotese`: as sequências esperadas foram escritas sem execuções reais. Calibre-as com os
  primeiros resultados e mude o status para `calibrada` no JSON da suite.

## Privacidade
O trace não contém prompt, comando nem conteúdo de arquivo. Mesmo assim, não versione `evals/runs/` (está no `.gitignore`).
