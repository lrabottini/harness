# Desvios da spec e Change Request

Desvio é quando a realidade do código não cabe no que foi aprovado. Pode ser: uma regra que não se sustenta, um contrato que não é possível como descrito, uma dependência que não existe, uma decisão de arquitetura inviável.

## Quando é desvio
- O código precisa de comportamento diferente do aprovado na spec ou na arquitetura.
- Uma restrição descrita não vale na prática.
- Uma decisão de arquitetura (DA) se mostrou impossível ou muito cara.

Quando **não** é desvio: detalhe de implementação que a spec não trata (nomes de variáveis, organização interna). Esses ficam à escolha do dev, dentro do padrão do repositório.

## Processo
1. **Pare a fatia afetada.** Não implemente o desvio.
2. **Descreva** o problema com evidência: o que a spec diz, o que o código exige, o teste que falha, o custo de cada opção.
3. **Abra o CR** (`changes/CR-NNN.md`, modelo em `templates/CR.md`) com o status `aberto`.
4. **Decisão do dono:** aceito, recusado, ou aceito com ressalva. O dono é quem assinou o artefato que muda.
5. **Se aceito:** atualize o artefato (spec ou arquitetura) com nova versão e reaprovação do portão afetado, e só então implemente.
6. **Se recusado:** a fatia muda de desenho ou para. Registre no STATUS.

## Regra do checador
O `dev_check.py` bloqueia o merge com qualquer CR `aberto` ou `pendente`. CR sem status é importante. Isso garante que nenhum desvio entra sem decisão.

## O que não fazer
- Implementar o desvio e "atualizar a spec depois".
- Mudar o teste para acomodar o desvio (proibido: ver `test-implementation`).
- Fechar o CR sozinho: quem decide é o dono do artefato, não quem implementa.
