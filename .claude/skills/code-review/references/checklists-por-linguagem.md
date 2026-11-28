# Checklists por linguagem

Pontos que costumam escapar do linter e do teste. Use como lembrete, não como lista de exigências.

## C# / .NET
- `async void` fora de handler de evento; `.Result` ou `.Wait()` em código assíncrono.
- `IDisposable` sem `using` ou `await using`: conexão e stream vazando.
- LINQ com execução adiada consumida duas vezes (enumeração múltipla) ou dentro de laço.
- `DateTime.Now` onde deveria ser UTC ou relógio injetado.
- String de conexão ou segredo em `appsettings.json` versionado.
- Consulta EF Core com `ToList()` antes de filtrar: traz tudo para a memória.
- Exceção genérica capturada e engolida; `throw ex` que apaga o stack trace.

## Java
- Recursos sem try-with-resources.
- `Optional.get()` sem `isPresent()`; `Optional` em parâmetro.
- `equals` sem `hashCode`; `==` onde deveria ser `equals` para strings e objetos.
- `@Transactional` com chamada interna (self-invocation) que não passa pelo proxy.
- Consulta JPA dentro de laço (N+1) sem `fetch join` ou `EntityGraph`.
- `catch (Exception e) {}`.

## TypeScript / JavaScript
- Promise sem `await` nem tratamento (floating promise).
- `any` que esconde tipo; `as` forçando tipo sem validação.
- `==` onde deveria ser `===`.
- `innerHTML` com dado de entrada: XSS.
- Dependência de ordem de módulos ou de estado global mutável.
- Consulta a API sem timeout e sem tratamento do erro de rede.

## Python
- Argumento padrão mutável (`def f(x=[])`).
- `except:` ou `except Exception: pass`.
- `requests` sem `timeout=`.
- Consulta SQL com f-string ou `%` (injeção).
- `datetime.now()` sem timezone em lógica de negócio.
- Import circular escondido por import dentro de função.

## Go
- Erro ignorado com `_` em chamada que pode falhar.
- Goroutine sem forma de terminar (vazamento).
- `defer` dentro de laço segurando recursos.
- Acesso concorrente a mapa sem mutex.
- Comparação de erro por string em vez de `errors.Is`.
