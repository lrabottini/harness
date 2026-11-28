# Análise de causa raiz de falha de teste

Falha de teste não é diagnóstico. O diagnóstico é a causa, e a causa determina quem corrige.

## Passo a passo
1. **Reproduza isolado.** Rode só o teste que falhou, com a mesma seed e o mesmo commit. Se não reproduz, é instabilidade (ver `testes-instaveis.md`).
2. **Leia a mensagem completa**, não só a primeira linha. Anote o tipo da exceção e o ponto do stack trace que é do seu código.
3. **Compare com o último verde.** Qual foi a menor mudança entre o último commit que passou e o atual? `git diff <verde>..<vermelho> --stat` mostra o escopo.
4. **Pergunte cinco vezes "por quê?"** (5 porquês, Ohno). Pare quando a resposta for uma decisão ou uma condição que o sistema deveria tratar. Exemplo: o teste falhou porque o status era PAGO; por que o status era PAGO? Porque a transição não foi aplicada; por que não foi aplicada? Porque o evento de pagamento chegou depois. A causa é a ordem de eventos, não a asserção.
5. **Diagrama de Ishikawa** quando a falha tem muitas causas candidatas: agrupe em método, máquina, material (dado), medida, ambiente e pessoas. Cada categoria vira uma pergunta a responder com evidência.
6. **Classifique** (ver `classificacao-falhas.md`) e registre a evidência que sustenta a classificação.

## Erros comuns
- Corrigir o sintoma (aumentar timeout, reordenar a asserção) sem achar a causa.
- Atribuir ao ambiente sem tê-lo verificado.
- Tratar a primeira falha do log como a causa quando as outras são consequência.
- Declarar causa sem reproduzir.

## Saída
Causa raiz em uma frase, a evidência que a sustenta, a classe e o destino. Sem isso a falha fica em `classificacao-falhas.md` com "investigar", que não é classificação.
