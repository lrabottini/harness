#!/usr/bin/env python3
"""Inventário read-only do contexto do projeto para a solution-architecture.

Detecta linguagem e versão, runtime, banco, cache, mensageria, protocolos, autenticação,
observabilidade, testes, migrações e infraestrutura. Lê apenas metadados e palavras-chave.
NUNCA imprime linhas de configuração: strings de conexão, senhas e chaves não saem daqui.

Uso: scan_stack.py [PROJETO] [--out docs/specs/<feature>/03-stack-context.md]"""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, os, re, sys
from collections import defaultdict
from datetime import date
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "bin", "obj", "target", "dist", "build", ".venv", "venv",
             "__pycache__", ".idea", ".vs", "packages", "vendor", ".gradle", "coverage"}
SENSITIVE_NAMES = re.compile(r"(^\.env|secret|credential|\.pem$|\.key$|\.p12$|\.pfx$|id_rsa)", re.I)
MAX_BYTES = 1_000_000
SCAN_SUFFIXES = {".cs", ".csproj", ".sln", ".props", ".config", ".json", ".xml", ".wsdl", ".xsd",
                 ".yml", ".yaml", ".properties", ".gradle", ".kts", ".toml", ".txt", ".py", ".java",
                 ".ts", ".js", ".go", ".proto", ".graphql", ".sql", ".tf", ".ini", ".conf", ".mod", ".md", ""}
NAMED = {"pom.xml", "package.json", "go.mod", "requirements.txt", "pyproject.toml", "setup.py"}

CONTENT_RULES = [
    ("Banco de dados", "SQL Server", r"SqlServer|System\.Data\.SqlClient|Microsoft\.Data\.SqlClient|mssql"),
    ("Banco de dados", "Oracle", r"Oracle\.ManagedDataAccess|Oracle\.EntityFrameworkCore|ojdbc|oracledb|Oracle\.DataAccess"),
    ("Banco de dados", "PostgreSQL", r"Npgsql|psycopg|org\.postgresql|\bpostgres(ql)?\b"),
    ("Banco de dados", "MySQL/MariaDB", r"MySql\.Data|mysql-connector|org\.mariadb|\bmariadb\b|\bmysql\b"),
    ("Banco de dados", "MongoDB", r"MongoDB\.Driver|pymongo|\bmongoose\b|\bmongodb\b"),
    ("Banco de dados", "DB2", r"IBM\.Data\.DB2|ibm_db|com\.ibm\.db2"),
    ("Cache", "Redis", r"StackExchange\.Redis|\bredis\b|ioredis"),
    ("Cache", "Memcached", r"memcached|EnyimMemcached"),
    ("Mensageria", "Kafka", r"Confluent\.Kafka|kafka-clients|kafkajs|\bkafka\b"),
    ("Mensageria", "RabbitMQ", r"RabbitMQ\.Client|amqplib|spring-rabbit|\bamqp\b"),
    ("Mensageria", "Azure Service Bus", r"Azure\.Messaging\.ServiceBus"),
    ("Mensageria", "Amazon SQS/SNS", r"AWSSDK\.SQS|AWSSDK\.SNS|client\('sqs'\)"),
    ("Protocolo", "SOAP", r"soap:Envelope|<wsdl:|System\.ServiceModel|@WebService|\bSOAP\b"),
    ("Protocolo", "REST/HTTP", r"\[ApiController\]|MapGet\(|MapPost\(|@RestController|@GetMapping|app\.get\(|router\.(get|post)\(|openapi:|swagger:"),
    ("Protocolo", "gRPC", r"Grpc\.(Core|Net)|\bgrpc\b|service\s+\w+\s*\{\s*rpc"),
    ("Protocolo", "GraphQL", r"typeDefs|HotChocolate|graphene|\bGraphQL\b"),
    ("Autenticação", "OAuth2/OIDC/JWT", r"JwtBearer|OpenIdConnect|\bOAuth\b|passport-jwt|spring-security|jsonwebtoken"),
    ("Observabilidade", "OpenTelemetry/APM/logs", r"OpenTelemetry|Serilog|Application Insights|micrometer|prometheus|\bwinston\b|dynatrace|newrelic"),
    ("Testes", "Frameworks de teste", r"\bxunit\b|\bnunit\b|mstest|\bjunit\b|pytest|\bjest\b|mocha|Testcontainers"),
    ("Migrações", "Ferramenta de migração", r"Flyway|Liquibase|EntityFrameworkCore\.Design|\balembic\b"),
    ("Integração", "Cliente HTTP", r"HttpClient|RestTemplate|WebClient|requests\.(get|post)|\baxios\b"),
]
PATH_RULES = [
    ("Runtime", ".NET", lambda p: p.suffix in {".csproj", ".sln"}),
    ("Runtime", "Java", lambda p: p.name in {"pom.xml", "build.gradle", "build.gradle.kts"}),
    ("Runtime", "Node.js", lambda p: p.name == "package.json"),
    ("Runtime", "Python", lambda p: p.name in {"pyproject.toml", "requirements.txt", "setup.py"}),
    ("Runtime", "Go", lambda p: p.name == "go.mod"),
    ("Container", "Docker", lambda p: p.name.startswith("Dockerfile") or p.name in {"docker-compose.yml", "docker-compose.yaml"}),
    ("Protocolo", "SOAP", lambda p: p.suffix == ".wsdl"),
    ("Protocolo", "gRPC", lambda p: p.suffix == ".proto"),
    ("Protocolo", "GraphQL", lambda p: p.suffix == ".graphql"),
    ("Contrato", "OpenAPI/Swagger", lambda p: p.name.lower() in {"openapi.yaml", "openapi.json", "swagger.json", "swagger.yaml"}),
    ("Contrato", "AsyncAPI", lambda p: "asyncapi" in p.name.lower()),
    ("IaC", "Terraform", lambda p: p.suffix == ".tf"),
]
K8S = re.compile(r"kind:\s*Deployment")
SERVERLESS = re.compile(r"AWS::Serverless|serverless\.yml|Resources:\s*\n\s*\w+:\s*\n\s*Type:\s*AWS::")
VERSIONS = [
    (re.compile(r"<TargetFramework>(net[\w.]+)</TargetFramework>"), "Versão .NET"),
    (re.compile(r"<java\.version>([\d.]+)</java\.version>"), "Versão Java"),
    (re.compile(r'"engines"\s*:\s*\{[^}]*"node"\s*:\s*"([^"]+)"', re.S), "Versão Node.js (engines)"),
]
EXPECTED = {
    "Runtime": "Linguagem e runtime. Qual a versão em produção?",
    "Banco de dados": "Qual SGBD, versão e edição estão em produção? Há réplicas?",
    "Protocolo": "Quais protocolos a aplicação expõe e consome (REST, SOAP, gRPC, eventos)?",
    "Autenticação": "Como os usuários e serviços se autenticam?",
    "Observabilidade": "Quais logs, métricas e traces existem em produção?",
    "Container": "Como a aplicação é empacotada e executada (container, VM, serverless)?",
}

def iter_files(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for name in fn:
            p = Path(dp) / name
            if SENSITIVE_NAMES.search(name):
                continue
            if p.suffix.lower() not in SCAN_SUFFIXES and name not in NAMED and not name.startswith("Dockerfile"):
                continue
            try:
                if p.stat().st_size > MAX_BYTES:
                    continue
            except OSError:
                continue
            yield p

def scan(root):
    found = defaultdict(lambda: defaultdict(set))
    versions = {}
    for p in iter_files(root):
        rel = p.relative_to(root).as_posix()
        for cat, label, cond in PATH_RULES:
            if cond(p):
                found[cat][label].add(rel)
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for cat, label, rx in CONTENT_RULES:
            if re.search(rx, text):
                found[cat][label].add(rel)
        if K8S.search(text):
            found["Orquestração"]["Kubernetes"].add(rel)
        if SERVERLESS.search(text):
            found["Container"]["Serverless (IaC)"].add(rel)
        for rx, name in VERSIONS:
            m = rx.search(text)
            if m and name not in versions:
                versions[name] = (m.group(1), rel)
    return found, versions

def render(root, found, versions):
    out = [f"# Contexto do projeto (inventário automático)", "",
           f"Gerado por `scan_stack.py` em {date.today().isoformat()} sobre `{root.name}`. Somente metadados e palavras-chave; nenhum valor de configuração foi lido para este relatório.", "",
           "| Categoria | Tecnologia | Evidência (arquivos) | Ocorrências | Confiança |", "|---|---|---|---|---|"]
    for cat in sorted(found):
        for label in sorted(found[cat]):
            files = sorted(found[cat][label])
            conf = "alta" if len(files) >= 2 or any(f.endswith((".csproj", "pom.xml", "package.json", "go.mod", "requirements.txt", ".wsdl", ".proto")) for f in files) else "média"
            shown = ", ".join(f"`{f}`" for f in files[:4]) + (f" (+{len(files)-4})" if len(files) > 4 else "")
            out.append(f"| {cat} | {label} | {shown} | {len(files)} | {conf} |")
    if versions:
        out += ["", "## Versões detectadas", ""]
        for name, (v, rel) in versions.items():
            out.append(f"- {name}: `{v}` (`{rel}`)")
    gaps = [(cat, q) for cat, q in EXPECTED.items() if cat not in found]
    out += ["", "## Lacunas de contexto (perguntar ao time)", ""]
    if gaps:
        out += [f"- **{cat}:** {q}" for cat, q in gaps]
    else:
        out.append("- Nenhuma lacuna nas categorias esperadas. Confirme as versões e a configuração de produção.")
    out += ["", "## Limites", "", "- Detecção heurística: palavra-chave em código pode ser comentário, código morto ou teste.",
            "- Confirmar com o time o que está em produção. Ambiente de desenvolvimento pode diferir.",
            "- Configuração de produção, quando existir, deve ser fornecida pelo time por canal seguro, nunca colada no chat."]
    return "\n".join(out) + "\n"

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto", nargs="?", default=".")
    ap.add_argument("--out")
    a = ap.parse_args()
    root = Path(a.projeto).resolve()
    if not root.is_dir():
        print(f"Não é diretório: {root}", file=sys.stderr); sys.exit(2)
    found, versions = scan(root)
    report = render(root, found, versions)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(report, encoding="utf-8")
        print(f"Inventário gravado em {a.out}")
    else:
        print(report)

if __name__ == "__main__":
    main()
