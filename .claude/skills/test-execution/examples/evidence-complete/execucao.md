# Execução — TKT-1-demo
- comando: dotnet test --logger "junit;LogFilePath=evidence/junit.xml" && python scripts/gate.py --quick
- commit: a1b2c3d4e5f6
- runtime: .NET 8.0.100, Python 3.12.3
- dependencias: lockfile sha256 9f2c...e1 (packages.lock.json)
- data: 2026-12-03
- etapa: pr
- ambiente: paridade (SQL Server 2022, dados sintéticos de 50 mil pedidos), máquina CI ubuntu-22.04
- ordem: fixa
- resultado: 3 testes executados, 3 passaram, 0 falharam, 1 ignorado com ticket TKT-1
