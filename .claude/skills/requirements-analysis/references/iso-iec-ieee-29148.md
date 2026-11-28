# ISO/IEC/IEEE 29148: qualidade de requisitos

A norma ISO/IEC/IEEE 29148 define o processo e as características de requisitos de qualidade. Cada requisito deve ser:

| Característica | Pergunta de verificação | Como o harness verifica |
|---|---|---|
| Necessário | Por que existe? Qual necessidade atende? | Campo `origem` obrigatório |
| Inequívoco | Só cabe uma interpretação? | Termos vagos detectados (`gap_check.py`) |
| Completo | Tem entradas, saídas, condições e exceções? | Campos `erros_e_bordas` e `criterio_aceite` |
| Consistente | Conflita com outro requisito ou fonte? | Seção de conflitos entre fontes |
| Viável | Pode ser feito com as restrições conhecidas? | Restrição `RC` com origem; avaliação na arquitetura |
| Verificável | Dá para provar que foi atendido? | Critério em Dado/Quando/Então com valor |
| Correto | Representa a necessidade real? | Confirmação por responsável |
| Rastreável | Liga-se à origem e ao teste? | Campo `origem` e matriz |

## Conjunto de requisitos
Além de cada requisito, o conjunto deve ser completo (cobre o escopo), consistente (sem conflito entre si), possível (cabe nas restrições) e modificável (cada requisito isolado, sem duplicidade).

## Uso
A norma é o critério de revisão do requisito. O `gap_check.py` implementa as características verificáveis automaticamente; inequívoco, correto e viável exigem pessoa.
