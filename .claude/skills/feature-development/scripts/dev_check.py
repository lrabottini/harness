#!/usr/bin/env python3
"""Checador da implementação (feature-development). Confere, sem executar código, o que a mudança entrega.

Uso (com git):
  dev_check.py --feature-dir docs/specs/<feature> [--repo .] [--base origin/main]
Uso (sem git, para testes e revisão de patch):
  dev_check.py --feature-dir ... --diff-file mudanca.patch --branch feat/X --commits-file commits.txt
Opções: --all | --json | --max-blocking 5
Código de saída 1 se houver bloqueante. A execução dos testes é da test-execution."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, json, os, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = {"bloqueante": 0, "importante": 1, "desejável": 2}
D = {
    "autor": "Dev (autor da mudança)",
    "escopo": "Dev e tech lead",
    "seguranca": "Segurança",
    "dpo": "DPO / privacidade",
    "arquitetura": "Arquiteto / tech lead",
    "po": "PO / solicitante",
    "revisor": "Revisor (staff)",
}
PROTECTED = [r"^\.claude/", r"^CLAUDE\.md$", r"^\.github/", r"(^|/)harness\.config\.json$",
             r"^scripts/(gate|install-git-hooks|check-traceability)", r"^docs/guardrails/"]
TEST_FILE = re.compile(r"(^|/)(tests?|specs?)/|(test|spec)[^/]*\.(py|cs|java|kt|ts|tsx|js|jsx|go)$|\.(test|spec)\.[jt]sx?$|Tests?\.(cs|java|kt)$", re.I)
CONTRACT_FILE = re.compile(r"\.(proto|graphql|wsdl|xsd|avsc)$|(openapi|swagger|asyncapi).*\.(ya?ml|json)$|schema.*\.json$", re.I)
MIGRATION_FILE = re.compile(r"(^|/)(migrations?|db/migrate)/|\.sql$", re.I)
ASSERT = re.compile(r"\bassert\w*\b|\bexpect\(|\bAssert\.|\.Should\(", re.I)
SKIP = re.compile(r"pytest\.mark\.skip|\.skip\(|\bxit\(|@Disabled|\[Ignore|t\.Skip\(", re.I)
TICKET = re.compile(r"\b(?!(?:CEN|FF|QAS|RNF|RF|RN|OP|MSG|CAP|DA|BUG)-)[A-Z]{2,}-\d+\b|#\d+")
TODO = re.compile(r"\b(TODO|FIXME|XXX)\b")
EMPTY_CATCH = re.compile(r"except\s*(\w+\s*)?:\s*pass\b|catch\s*(\([^)]*\))?\s*\{\s*\}")
LOG = re.compile(r"\b(logger|log|logging|_logger)\.\w+\(|console\.log\(|Console\.Write|System\.out\.print|\bprint\(", re.I)
LOG_UNSTRUCT = re.compile(r"\bprint\(|console\.log\(|Console\.WriteLine\(|System\.out\.print", re.I)
BREAK = re.compile(r"\b(required|obrigat\w+|type|tipo|enum)\b|\"[A-Za-z_]+\"\s*:|^\s*[A-Za-z_]+:\s", re.I)
DESTRUCTIVE = re.compile(r"\bDROP\s+(TABLE|COLUMN)\b|\bRENAME\b|\bTRUNCATE\b|ALTER\s+COLUMN.*NOT\s+NULL", re.I)
FLAG_USE = re.compile(r"FeatureFlag|feature_flag|IsEnabled\(|isEnabled\(|useFeature\(|FeatureManager", re.I)
FLAG_MARK = re.compile(r"harness:flag\s+\S+\s+remove-ate\s+\d{4}-\d{2}-\d{2}")
CONTRACT_APPROVED = re.compile(r"harness:contract-approved\s+ADR-\d+")
CONVENTIONAL = re.compile(r"^(feat|fix|chore|refactor|test|docs|perf|build|ci)(\([\w./-]+\))?!?: .+")
REF = re.compile(r"\b(RF|RN|RC|RNF|CEN|OP|MSG|BUG)-\d+\b|[A-Z]{2,}-\d+")
BRANCH = re.compile(r"^(feat|fix|chore|refactor|test)/[A-Za-z0-9._-]+$")
SIZE_MAX_FILES, SIZE_MAX_LINES = 20, 400
MANIFEST = re.compile(r"(^|/)(package\.json|.*\.csproj|pom\.xml|requirements\.txt|go\.mod|build\.gradle(\.kts)?)$", re.I)
DEP = re.compile(r'PackageReference\s+Include=|"[@\w./-]+"\s*:\s*"[\^~]?\d|^\s*[\w.-]+\s*[=<>~]=?\s*\d|<dependency>|implementation\(|^require\s|^\s+[\w./-]+\s+v\d', re.I)
INTEG = re.compile(r"HttpClient|RestTemplate|WebClient|KafkaProducer|Confluent\.Kafka|IProducer|IConsumer|grpc\.|requests\.(get|post)|axios\.", re.I)

def norm(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower()

def parse_diff(text):
    files, cur, old = {}, None, None
    for line in text.splitlines():
        if line.startswith("--- "):
            p = line[4:].strip()
            old = None if p == "/dev/null" else (p[2:] if p.startswith("a/") else p)
        elif line.startswith("+++ "):
            p = line[4:].strip()
            if p == "/dev/null":
                cur = files.setdefault(old or "?", {"added": [], "removed": []})
            else:
                p = p[2:] if p.startswith("b/") else p
                cur = files.setdefault(p, {"added": [], "removed": []})
        elif line.startswith("diff --git"):
            cur = None
        elif cur is not None and line.startswith("+"):
            cur["added"].append(line[1:])
        elif cur is not None and line.startswith("-"):
            cur["removed"].append(line[1:])
    return files

def personal_fields(spec_path):
    out = {}
    if not spec_path.exists(): return out
    header = None
    for l in spec_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = l.strip()
        if not s.startswith("|"):
            header = None; continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
        if header is None:
            header = [norm(c) for c in cells]; continue
        row = dict(zip(header, cells))
        campo, classe = row.get("campo", ""), norm(row.get("classe", ""))
        if campo and any(k in classe for k in ("pessoal", "sensivel", "menor", "financeiro")):
            out[campo] = classe
    return out

def status_gates(feature_dir):
    st = feature_dir / "STATUS.md"
    res = {}
    if not st.exists(): return None
    for g in ("G0", "G1", "G2"):
        res[g] = any(g in l and "aprovad" in norm(l) for l in st.read_text(encoding="utf-8", errors="ignore").splitlines())
    return res

def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--feature-dir", required=True)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--diff-file")
    ap.add_argument("--branch")
    ap.add_argument("--commits-file")
    ap.add_argument("--sugestoes", help="sugestões de correção da revisão (evidence/revisao/sugestoes-*.md)")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-blocking", type=int, default=5)
    a = ap.parse_args()
    repo, fdir = Path(a.repo), Path(a.feature_dir)
    gaps = []
    def add(p, d, item, q, why, sug=None, fmt=None):
        gaps.append({"prioridade": p, "destinatario": d, "item": item, "pergunta": q, "por_que": why, "sugestao": sug, "formato": fmt})

    # insumos
    if a.diff_file:
        diff = Path(a.diff_file).read_text(encoding="utf-8", errors="ignore")
    else:
        diff = git(repo, "diff", f"{a.base}...HEAD", "--unified=0")
    files = parse_diff(diff)
    branch = a.branch or git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    if a.commits_file:
        commits = [l for l in Path(a.commits_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    else:
        commits = [l for l in git(repo, "log", f"{a.base}..HEAD", "--format=%s").splitlines() if l.strip()]
    cfg = {}
    try:
        cfg = json.loads((repo / ".claude" / "harness.config.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    protected_branches = cfg.get("protected_branches", ["main", "master", "develop", "release", "production"])

    # 1. portões da feature e pasta
    if not fdir.exists():
        add("bloqueante", D["po"], str(fdir), "Não existe pasta da feature com especificação e arquitetura aprovadas. Esta mudança já passou pela análise?", "Código sem especificação aprovada vira implementação sem critério.", None, "feature promovida de demanda, com G0, G1 e G2")
    gates = status_gates(fdir)
    if gates is None:
        add("bloqueante", D["po"], "STATUS.md", "Falta STATUS.md com os portões da feature.", "Sem registro de aprovação não há como saber o que foi decidido.")
    else:
        for g, ok in gates.items():
            if not ok:
                add("bloqueante", D["po"], f"portão {g}", f"O portão {g} não tem aprovação registrada no STATUS.md. Quem aprovou e quando?", "Implementar sem o portão aprovado inverte a ordem de decisão.", None, "linha do STATUS com 'aprovado', aprovador e data")

    # 2. branch e commits
    if branch in protected_branches:
        add("bloqueante", D["autor"], f"branch {branch}", f"A mudança está na branch protegida ‘{branch}’. Crie feat/, fix/ ou chore/ com o ticket.", "Commit direto em branch protegida contorna a revisão.", f"git checkout -b feat/<ticket>-<slug>")
    elif not BRANCH.match(branch):
        add("importante", D["autor"], f"branch {branch}", f"O nome da branch ‘{branch}’ não segue feat|fix|chore|refactor|test/<ticket>-<slug>.", "Nome padronizado permite rastrear a mudança até o ticket.", None, "feat/TKT-123-slug")
    for c in commits:
        if not CONVENTIONAL.match(c):
            add("bloqueante", D["autor"], c[:40], f"A mensagem ‘{c[:50]}’ não segue Conventional Commits (tipo(escopo): descrição).", "Histórico não estruturado impede gerar notas de release e rastrear a origem.", None, "feat(escopo): descrição (RF-001, CEN-001)")
        elif not REF.search(c):
            add("importante", D["autor"], c[:40], f"A mensagem ‘{c[:50]}’ não cita RF, RN, CEN ou ticket.", "Commit sem referência não liga a mudança ao requisito.", None, "acrescente (RF-xxx) ou (CEN-xxx)")

    # 3. escopo declarado
    escopo_p = fdir / "evidence" / "escopo-arquivos.txt"
    globs = [l.strip() for l in escopo_p.read_text(encoding="utf-8").splitlines() if l.strip()] if escopo_p.exists() else []
    if not globs:
        add("importante", D["escopo"], "escopo", "Não há escopo declarado. Quais caminhos esta feature pode alterar?", "Sem escopo declarado, qualquer arquivo é aceito como parte da feature.", None, "um padrão por linha em evidence/escopo-arquivos.txt")
    for path in sorted(files):
        if globs and not any(_glob(path, g) for g in globs):
            add("bloqueante", D["escopo"], path, f"{path} está fora do escopo declarado. Faz parte desta feature, ou é outra mudança?", "Arquivo fora do escopo é mudança escondida dentro de outra.", None, "incluir no escopo (com aprovação) ou remover do diff")
        if any(re.search(p, path) for p in PROTECTED):
            add("bloqueante", D["revisor"], path, f"{path} é parte do harness ou da configuração de gates. Só o dono do harness altera, por PR.", "Alterar o próprio controle permite desligar a proteção.", None, "PR separado aprovado pelo dono do harness")

    # 4. conteúdo do diff
    all_added = []
    total_lines = 0
    for path, f in files.items():
        added, removed = f["added"], f["removed"]
        total_lines += len(added) + len(removed)
        all_added += added
        is_test = bool(TEST_FILE.search(path))
        if is_test:
            rem_a = sum(1 for l in removed if ASSERT.search(l))
            add_a = sum(1 for l in added if ASSERT.search(l))
            if rem_a > add_a:
                add("bloqueante", D["autor"], path, f"{path} remove {rem_a} asserção(ões) e adiciona {add_a}. Por que o teste enfraqueceu?", "Teste que perde asserção passa esconder a falha.", None, "manter ou trocar a asserção, nunca apagar sem substituto")
            for l in added:
                if SKIP.search(l) and not TICKET.search(l):
                    add("bloqueante", D["revisor"], path, f"{path} adiciona teste desativado sem ticket.", "Teste desativado sem prazo vira teste que nunca volta.", None, "ticket na mesma linha ou no marcador")
                    break
        else:
            if any(EMPTY_CATCH.search(l) for l in added) or _catch_then_pass(added):
                add("bloqueante", D["autor"], path, f"{path} engole exceção (captura vazia). Trate ou propague o erro com contexto.", "Exceção engolida esconde a falha em produção.", None, "tratar, registrar com contexto ou propagar")
            if any(TODO.search(l) and not TICKET.search(l) for l in added):
                add("bloqueante", D["autor"], path, f"{path} tem TODO ou FIXME sem ticket.", "A política proíbe TODO sem ticket: sem ticket a pendência não é cobrada.", None, "TODO com ticket: TODO(TKT-123): …")
            unstruct = [l for l in added if LOG_UNSTRUCT.search(l)]
            if unstruct:
                add("importante", D["revisor"], path, f"{path} usa saída não estruturada ({unstruct[0].strip()[:50]}). Use o logger com níveis e correlation ID.", "Log não estruturado não é consultável em produção.")
            comment_code = [l for l in added if re.match(r"^\s*(//|#)\s*.*[;{}]\s*$", l)]
            if comment_code:
                add("importante", D["autor"], path, f"{path} parece conter código comentado. Remova ou explique.", "Código comentado confunde a revisão e apodrece.", None, "remover")

        # dados pessoais em log
        if not is_test:
            pf = personal_fields(fdir / "02-spec.md")
            for l in added:
                if LOG.search(l):
                    for campo, classe in pf.items():
                        if re.search(rf"\b{re.escape(campo)}\b", l):
                            sev = "bloqueante" if ("sensivel" in classe or "menor" in classe) else "importante"
                            add(sev, D["dpo"], path, f"{path} registra ‘{campo}’ (classe {classe}) em log. Mascare ou remova do log.", "Dado pessoal em log é dado pessoal fora do controle de retenção.", None, "ID opaco ou máscara")
                            break

        # contrato
        if CONTRACT_FILE.search(path):
            broke = [l for l in removed if BREAK.search(l)] + [l for l in added if re.search(r"\brequired\b|\bobrigat", l, re.I)]
            if broke:
                adr_ok = any(re.search(r"Quebra de contrato", p.read_text(encoding="utf-8", errors="ignore")) and fdir.name in p.read_text(encoding="utf-8", errors="ignore")
                             for p in (repo / "docs" / "adr").glob("*.md")) if (repo / "docs" / "adr").exists() else False
                if not adr_ok:
                    add("bloqueante", D["arquitetura"], path, f"{path} altera contrato de forma que pode quebrar consumidor (campo removido, tipo mudado ou tornado obrigatório). Há ADR de quebra de contrato?", "Quebra de contrato sem ADR e sem plano de versão quebra quem já consome.", None, "ADR com 'Quebra de contrato' citando a feature, e versão nova")
            elif any(l.strip() for l in added):
                add("desejável", D["arquitetura"], path, f"{path} adiciona campos ao contrato. Confirme que são opcionais.", "Adição compatível ainda precisa ser declarada.")

        # migração
        if MIGRATION_FILE.search(path):
            destr = [l for l in added if DESTRUCTIVE.search(l)]
            if destr and not any(CONTRACT_APPROVED.search(l) for l in added):
                add("bloqueante", D["arquitetura"], path, f"{path} faz alteração destrutiva ({destr[0].strip()[:60]}). Use expand/contract em etapas separadas, ou aprove com ADR.", "Migração destrutiva em uma etapa impede rollback e quebra a versão antiga em execução.", None, "harness:contract-approved ADR-xxx, ou separar em fases")

    # 5. feature flags
    flags_used = [p for p, f in files.items() if not TEST_FILE.search(p) and any(FLAG_USE.search(l) for l in f["added"])]
    if flags_used and not any(FLAG_MARK.search(l) for l in all_added):
        add("importante", D["revisor"], ", ".join(flags_used[:3]), "A mudança usa feature flag sem data de remoção. Quando a flag sai?", "Flag esquecida vira código morto com dois caminhos.", None, "harness:flag <nome> remove-ate AAAA-MM-DD")

    # 6. segredos e PII no conteúdo adicionado
    try:
        sys.path.insert(0, str(HERE.parents[2] / "hooks"))
        from scanner import scan_text
        seen = set()
        for path, f in files.items():
            for lvl, cat, ln, _ in scan_text("\n".join(f["added"])):
                if lvl == "high" and (path, cat) not in seen:
                    seen.add((path, cat))
                    add("bloqueante", D["seguranca"], path, f"{path} contém {cat} no conteúdo adicionado.", "Segredo ou PII real no código vai para o histórico do git.", None, "variável de ambiente ou dado sintético")
    except Exception:
        pass

    # 7. tamanho da mudança (PR pequeno revisa melhor)
    if len(files) > SIZE_MAX_FILES or total_lines > SIZE_MAX_LINES:
        add("importante", D["revisor"], "tamanho", f"A mudança toca {len(files)} arquivos e {total_lines} linhas. Dá para dividir em fatias?", "PR grande reduz a qualidade da revisão e aumenta o raio de falha.", None, "uma fatia vertical por PR")

    # 8. change requests abertos
    for cr in sorted((fdir / "changes").glob("CR-*.md")) if (fdir / "changes").exists() else []:
        t = cr.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"Status:\**\s*([^\n]+)", t)
        if not m:
            add("importante", D["po"], cr.name, f"{cr.name} não tem status. Está aberto, aceito ou recusado?", "CR sem status não se sabe se a mudança foi autorizada.")
        elif re.search(r"aberto|pendente", norm(m.group(1))):
            add("bloqueante", D["po"], cr.name, f"{cr.name} está aberto. A mudança depende de decisão do dono da spec ou da arquitetura.", "Implementar desvio sem decisão do dono é a forma mais comum de divergência silenciosa.", None, "aceito | recusado | aceito com ressalva")

    # 9. evolução arquitetural: AR abertos, premissas refutadas, FF falhando, dependências e integrações novas
    changes_dir = fdir / "changes"
    ar_files = sorted(changes_dir.glob("AR-*.md")) if changes_dir.exists() else []
    arq_parts = [p.read_text(encoding="utf-8", errors="ignore") for p in ar_files]
    adr_dir = repo / "docs" / "adr"
    if adr_dir.exists():
        arq_parts += [p.read_text(encoding="utf-8", errors="ignore") for p in adr_dir.glob("*.md")]
    arq_norm = norm("\n".join(arq_parts))
    for ar in ar_files:
        t = ar.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"Status:\**\s*([^\n]+)", t)
        if not m:
            add("importante", D["arquitetura"], ar.name, f"{ar.name} não tem status. A arquitetura respondeu?", "AR sem status não se sabe se a premissa foi revista.")
        elif re.search(r"aberto|pendente", norm(m.group(1))):
            add("bloqueante", D["arquitetura"], ar.name, f"{ar.name} aguarda decisão da arquitetura. A fatia afetada não pode seguir.", "Implementar sobre premissa em questão cria arquitetura de fato, sem decisão.", None, "aceito | recusado | aceito com ressalva, com nova versão de 03 ou ADR")
    prem = fdir / "evidence" / "premissas.md"
    if prem.exists():
        for l in prem.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.search(r"\b(PRE-\d+)\b.*\b(refutad[oa])\b", l, re.I)
            if m and norm(m.group(1)) not in arq_norm:
                add("bloqueante", D["arquitetura"], m.group(1), f"{m.group(1)} foi refutada na implementação e não tem AR nem ADR. Abra AR com a evidência.", "Premissa refutada que ninguém questiona vira defeito de arquitetura.", None, "AR-NNN citando PRE-xxx")
    ev_dir = fdir / "evidence"
    if ev_dir.exists():
        for ev in sorted(list(ev_dir.glob("*.txt")) + list(ev_dir.glob("*.md"))):
            for l in ev.read_text(encoding="utf-8", errors="ignore").splitlines():
                if re.search(r"(FAILED|FAIL|✗).*\bFF-\d+|\bFF-\d+.*(FAILED|FAIL|✗)", l):
                    for ff in set(re.findall(r"FF-\d+", l)):
                        if norm(ff) not in arq_norm:
                            add("bloqueante", D["arquitetura"], ff, f"{ff} falha na evidência {ev.name}. A regra está certa e a implementação errada, ou o contrário? Abra AR.", "Fitness function falhando é regra arquitetural violada, e só a arquitetura decide se a regra muda.", None, "AR-NNN citando FF-xxx")
    for path, f in files.items():
        if MANIFEST.search(path) and any(DEP.search(l) for l in f["added"]):
            if "depend" not in arq_norm:
                add("bloqueante", D["arquitetura"], path, f"{path} adiciona dependência sem ADR ou AR sobre dependência. Quem aprovou e qual o motivo?", "Dependência nova muda licença, superfície de ataque e manutenção.", None, "ADR de dependência ou AR com licença, CVE e alternativa")
        elif not TEST_FILE.search(path) and not MANIFEST.search(path):
            if any(INTEG.search(l) for l in f["added"]) and "integra" not in arq_norm:
                add("importante", D["arquitetura"], path, f"{path} introduz ponto de integração que o desenho pode não prever. A arquitetura prevê?", "Integração não desenhada cria acoplamento que ninguém governa.", None, "AR ou ADR citando a integração")

    # 10. sugestões da revisão: cada uma precisa ser implementada (com commit) ou recusada (com motivo)
    if a.sugestoes:
        sp = Path(a.sugestoes)
        if not sp.exists():
            add("bloqueante", D["revisor"], str(sp), "O arquivo de sugestões da revisão não existe.", "Sem sugestões a implementação não sabe o que a revisão pediu.")
        for l in (sp.read_text(encoding="utf-8", errors="ignore").splitlines() if sp.exists() else []):
            if not l.startswith("- SUG-"): continue
            sid = re.match(r"- (SUG-\d+)", l).group(1)
            st = re.search(r"status:\s*(\w+)", l); rot = re.search(r"rotulo:\s*(\w+)", l)
            loc = re.search(r"local:\s*([^|]+)", l); com = re.search(r"commit:\s*([0-9a-f]{7,40})", l)
            mot = re.search(r"motivo:\s*([^|]+)", l)
            status = st.group(1) if st else ""
            rotulo = rot.group(1) if rot else ""
            arq = loc.group(1).strip().split(":")[0] if loc else ""
            if status == "pendente":
                sev = "bloqueante" if rotulo in ("bloqueador", "alto") else "importante"
                add(sev, D["autor"], sid, f"{sid} ({rotulo or 'sem rótulo'}) em {loc.group(1).strip() if loc else '?'} ainda está pendente.", "Sugestão pendente de bloqueador ou alto impede o merge.", None, "implementada (com commit) ou recusada (com motivo)")
            elif status == "implementada":
                if not com:
                    add("bloqueante", D["autor"], sid, f"{sid} está marcada como implementada, mas sem commit.", "Implementação sem commit não se rastreia.", None, "commit: <hash>")
                if arq and arq not in files:
                    add("importante", D["autor"], sid, f"{sid} diz que mudou {arq}, mas esse arquivo não está no diff.", "Marcação de implementação que não corresponde ao diff.")
            elif status == "recusada":
                if not mot or not mot.group(1).strip():
                    add("bloqueante", D["revisor"], sid, f"{sid} foi recusada sem motivo.", "Recusa sem motivo esconde risco não discutido.", None, "motivo: <justificativa>")
            else:
                add("bloqueante", D["revisor"], sid, f"{sid} tem status inválido ({status or 'vazio'}).", "Status fora do conjunto não diz o que aconteceu.", None, "pendente | implementada | recusada")

    gaps.sort(key=lambda g: (ORDER[g["prioridade"]], g["destinatario"], g["item"]))
    for i, g in enumerate(gaps, 1): g["id"] = f"Q-{i:03d}"
    cnt = Counter(g["prioridade"] for g in gaps)
    verdict = "G5 NÃO APROVADO (há bloqueantes)" if cnt["bloqueante"] else ("G5 APROVÁVEL (há ressalvas)" if cnt["importante"] else "G5 OK")
    if a.json:
        print(json.dumps({"arquivos": len(files), "linhas": total_lines, "contagem": cnt, "veredito": verdict, "lacunas": gaps}, ensure_ascii=False, indent=1))
    else:
        out = [f"# Checagem da implementação ({branch})", f"{len(files)} arquivos · {total_lines} linhas · {cnt['bloqueante']} bloqueantes · {cnt['importante']} importantes · {cnt['desejável']} desejáveis → **{verdict}**", ""]
        if a.all: rodada, titulo = gaps, "Todos os achados"
        else:
            rodada = [g for g in gaps if g["prioridade"] == "bloqueante"][:a.max_blocking]
            titulo = f"Rodada atual (até {a.max_blocking} bloqueantes)"
            if not rodada:
                rodada = [g for g in gaps if g["prioridade"] == "importante"][:a.max_blocking]
                titulo = f"Rodada atual (sem bloqueantes, até {a.max_blocking} importantes)"
        out.append(f"## {titulo}, por destinatário")
        by = defaultdict(list)
        for g in rodada: by[g["destinatario"]].append(g)
        for dest, items in by.items():
            out.append(f"\n### Para: {dest}")
            for g in items:
                out.append(f"**{g['id']} [{g['prioridade']}] {g['item']}** {g['pergunta']}")
                out.append(f"- Por que importa: {g['por_que']}")
                if g["sugestao"]: out.append(f"- Sugestão: {g['sugestao']}")
                if g["formato"]: out.append(f"- Formato: {g['formato']}")
        resto = [g for g in gaps if g not in rodada]
        if resto:
            out.append("\n## Na fila (não tratar agora)")
            out.append(", ".join(f"{g['id']} {g['item']} ({g['prioridade']})" for g in resto))
        print("\n".join(out))
    sys.exit(1 if cnt["bloqueante"] else 0)

def _catch_then_pass(lines):
    """Detecta 'except ...:' seguido de 'pass' em linhas separadas (e catch {} em duas linhas)."""
    nonblank = [l.strip() for l in lines if l.strip()]
    for i, l in enumerate(nonblank[:-1]):
        if re.match(r"^except\b", l) and nonblank[i + 1] == "pass":
            return True
        if re.match(r"^catch\b", l) and nonblank[i + 1] == "}" :
            return True
    return False

def _glob(path, pattern):
    import fnmatch
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-3] + "/") or path == pattern[:-3]
    return fnmatch.fnmatch(path, pattern)

if __name__ == "__main__":
    main()
