# Modelagem de ameaças: STRIDE, LINDDUN e as quatro perguntas

## As quatro perguntas (Adam Shostack)
1. **No que estamos trabalhando?** Diagrama de fluxo de dados com as fronteiras de confiança (ver `solution-architecture`).
2. **O que pode dar errado?** STRIDE por componente e por fluxo que cruza fronteira.
3. **O que fazemos a respeito?** Controle para cada ameaça relevante, com o caso que o verifica.
4. **Fizemos um bom trabalho?** Revisão: toda ameaça tem controle e caso; todo caso tem teste.

## STRIDE (Kohnfelder e Garg, 1999)
| Ameaça | Propriedade violada | Pergunta-guia | Exemplo |
|---|---|---|---|
| Spoofing | Autenticidade | Quem está fingindo ser quem? | Token de outro cliente |
| Tampering | Integridade | Dado pode ser alterado no caminho ou no repouso? | Preço alterado no cliente |
| Repudiation | Não repúdio | Uma ação pode ser negada sem prova? | Cancelamento sem registro de operador |
| Information disclosure | Confidencialidade | Dado pessoal ou segredo pode vazar? | id_cliente em log |
| Denial of service | Disponibilidade | Um cliente pode esgotar um recurso? | Consulta sem limite |
| Elevation of privilege | Autorização | Um papel pode fazer o que não deve? | Cliente cancela pedido de outro |

## LINDDUN (Wuyts, Sion e Joosen), para privacidade
Linkability (ligar registros ao mesmo titular) · Identifiability (identificar o titular) · Non-repudiation (negar não é possível quando deveria ser) · Detectability (saber que o dado existe) · Disclosure of information (vazar o conteúdo) · Unawareness (titular não sabe o que acontece) · Non-compliance (fora da lei ou da política).

Use LINDDUN quando o fluxo trata dado pessoal. Ameaças LINDDUN entram no 05 com o mesmo ID (AMEA-xxx) e o campo "Ameaça" indica a categoria.

## Como registrar no 05-security.md
| ID | Fronteira | Componente | Ameaça (STRIDE/LINDDUN) | Controle | Teste (SEC) | Status |
Cada linha aponta para um caso do catálogo. O security_check confere: controle declarado, caso existente, e caso de recusa para ameaças de execução (elevação, adulteração, divulgação).

## Armadilhas
- Modelar só o caminho feliz.
- Listar ameaças sem controle ("risco aceito" sem dono).
- Controle que existe no desenho e não no código: o caso de abuso é o que prova.
