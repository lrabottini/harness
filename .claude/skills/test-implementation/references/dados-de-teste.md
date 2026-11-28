# Dados de teste

## Regras
1. **Sintéticos sempre.** Nenhum dado de pessoa real, nem em fixture, nem em log, nem em nome de arquivo.
2. **Determinísticos.** O mesmo teste produz o mesmo resultado em qualquer máquina e em qualquer dia.
3. **Isolados.** Cada teste cria e remove seus dados. Nenhum teste lê dado que outro criou.
4. **Mínimos.** Só os campos que a regra usa. Os demais têm valor padrão do builder.
5. **Com o volume certo** quando o teste é de carga ou de consulta: a performance depende de volume.

## CPF, CNPJ e e-mail
- CPF e CNPJ de teste: inválidos (dígito verificador errado) ou marcados com o comentário `harness:allow-synthetic` na mesma linha.
- E-mail: somente em domínios de teste (`example.com`, `example.org`, `test.com`), como definido em `allowed_email_domains`.
- Cartão: número de teste conhecido de adquirente, nunca número real.

O scanner da harness bloqueia o que escapa dessas regras, no commit e no CI.

## Dados de produção
Proibido copiar dump de produção para teste. Se a massa precisa de volume realista, use gerador (factories com distribuição parecida) ou anonimização aprovada pelo DPO.
