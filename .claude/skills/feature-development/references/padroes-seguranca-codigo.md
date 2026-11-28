# Padrões de segurança no código

Os controles abaixo são obrigatórios no código de produção. A revisão de segurança (security-testing) confere; quem escreve aplica por padrão.

| Controle | Como aplicar | Erro comum |
|---|---|---|
| Validação de entrada | Lista permitida na borda, tamanho e formato explícitos | Validar só no cliente |
| Consultas parametrizadas | Parâmetros do driver ou ORM, nunca concatenação | Montar SQL com f-string |
| Autorização no servidor | Verificar acesso ao objeto **e** à função em cada operação | Esconder o botão na tela |
| Escape de saída | Codificação do contexto (HTML, URL, JSON) | Confiar que o framework escapa tudo |
| Criptografia | Biblioteca padrão e algoritmo atual; chaves do secret manager | Criar cifra própria ou usar MD5/SHA1 |
| Segredos | Variável de ambiente ou secret manager, nunca no código | Senha no `appsettings.json` versionado |
| Falha fechada | Negar por padrão quando a verificação falha | Liberar quando o serviço de autorização cai |
| Timeouts e limites | Em toda chamada externa, com retry limitado e jitter | Chamada sem timeout |
| Upload | Tipo verificado pelo conteúdo, tamanho limitado, armazenamento fora do webroot | Confiar na extensão |
| Desserialização | Tipos explícitos e allowlist | Desserializar objeto arbitrário |

O `dev_check.py` detecta segredo, PII e exceção engolida no diff. O resto é verificado na revisão e nos testes de abuso.
