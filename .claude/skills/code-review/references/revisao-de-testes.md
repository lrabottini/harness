# Revisão de testes

Teste é código, e merece revisão tão séria quanto a produção. Um teste fraco dá falsa confiança, que é pior que ausência de teste.

## Perguntas
1. **O teste falharia se a regra quebrasse?** Mude mentalmente a regra (troque o operador, o limite, o valor) e veja se algum teste falha. Se nenhum falha, o teste não prova nada.
2. **O nome diz a regra e o resultado?** `test_1` não diz nada; `test_boleto_fora_da_janela_nao_cancela` diz.
3. **A asserção verifica o valor esperado da regra ou o valor que o código devolve?** Asserção que repete o código é tautologia.
4. **Há número mágico na asserção?** O valor deve vir da mesma fonte da regra (constante), ou o teste acompanha o bug.
5. **O teste é determinístico?** Relógio, aleatoriedade, ordem, rede. Veja `test-implementation`.
6. **Cobre o caminho de erro?** Teste só do caminho feliz deixa o erro sem prova.
7. **Testes vazios ou tautológicos?** Teste sem asserção, `assert True`, asserção sobre mock do próprio objeto sob teste.
8. **Está no nível certo?** Teste unitário que sobe banco é lento e frágil; e2e para regra de negócio é caro.

## Sinais de teste frágil no diff
Muitos mocks, asserção sobre ordem de chamadas internas, dependência de dado de outro teste, setup de centenas de linhas.

## Pergunta de síntese
"Se eu trocar a regra de forma errada, o time percebe antes do cliente?" Se a resposta é não, o teste precisa de revisão antes da aprovação.
