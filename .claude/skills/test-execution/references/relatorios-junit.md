# Relatórios JUnit XML

O formato JUnit XML é o contrato entre o runner de testes e qualquer ferramenta que lê o resultado (CI, painel, este checador). Sem ele, a evidência é texto e não pode ser verificada por máquina.

## Estrutura mínima
```xml
<testsuite name="cancelamento" tests="4" failures="1" skipped="1">
  <testcase classname="tests.unitarios.test_regras" name="test_cancela_pago"/>
  <testcase classname="tests.unitarios.test_regras" name="test_transicao">
    <failure message="AssertionError: esperado CANCELADO">stack trace</failure>
  </testcase>
  <testcase classname="tests.integracao.test_pedido" name="test_legado">
    <skipped message="TKT-1: aguarda massa de paridade"/>
  </testcase>
</testsuite>
```

## Como gerar
| Runner | Comando |
|---|---|
| pytest | `pytest --junitxml=evidence/junit.xml` |
| .NET | `dotnet test --logger "junit;LogFilePath=evidence/junit.xml"` |
| Jest | `jest --reporters=jest-junit` |
| Go | `go test -v ./... \| go-junit-report > evidence/junit.xml` |
| JUnit (Maven) | o relatório `target/surefire-reports/*.xml` vai para `evidence/` |

## Regras
- **`skipped` exige mensagem com ticket.** O checador de implementação já bloqueia teste desativado sem ticket; aqui o relatório reforça.
- **Uma falha = um `<failure>`** com mensagem. Sem mensagem, a classificação não tem o que analisar.
- **O relatório é gerado na execução**, nunca editado à mão.
