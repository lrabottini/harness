# Keep a Changelog e versionamento semântico

Olivier Lacan mantém o formato Keep a Changelog: o changelog é para humanos, organizado por versão, com seção `Unreleased` para o que ainda não saiu.

## Regras
- Seção `## [Unreleased]` sempre presente no topo.
- Categorias: Added, Changed, Deprecated, Removed, Fixed, Security.
- Cada item cita o ticket ou o requisito (ex.: `TKT-1-demo: ...`).
- Data absoluta em cada versão publicada.
- Mudança que quebra contrato aparece como `Changed` com aviso explícito, e a versão maior sobe (SemVer).

## Versionamento semântico (SemVer 2.0.0)
MAJOR para quebra de contrato, MINOR para funcionalidade compatível, PATCH para correção compatível. A regra de quebra de contrato é a mesma de `contratos-e-compatibilidade` do feature-development.
