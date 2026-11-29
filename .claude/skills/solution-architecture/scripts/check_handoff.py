#!/usr/bin/env python3
"""Verifica os handoffs entre spec-writing (02) e solution-architecture (03).

Uso: check_handoff.py docs/specs/<feature>/

H1  toda decisão DA-xxx da spec está decidida na arquitetura (com ADR)
H2  a spec não nomeia tecnologia fora de linha com restrição RC-xxx
H3  cada RNF da análise de requisitos tem veredito na tabela de Adequação a RNF
H4  a arquitetura cita e possui o inventário do projeto (03-stack-context.md)
H5  veredito 'trocar': ADR-xxx e PERF-xxx na mesma linha, e a prova PERF passa no verificador
H6  veredito 'ajustar': plano com dono e prazo (data ou 'prazo')
H7  cada linha de RNF cita um cenário de qualidade (QAS-xxx)
H8  veredito 'trocar' ou 'ajustar' exige modelo de capacidade (CAP-xxx)
H9  cada ADR citada existe em docs/adr/ com reversibilidade (mão única | mão dupla) e data de revisão
H10 toda regra FF-xxx listada tem teste em tests/architecture/
H11 cada risco R-xxx tem todos os campos preenchidos (dono e plano incluídos)
H12 cada padrão adotado cita o QAS que o motiva
H13 as seções obrigatórias do 03 estão presentes
H14 cada premissa PRE-xxx tem status (confirmada | refutada | nao verificada)
Código de saída 1 se houver falha."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from perf_evidence_check import check as perf_check

TECH = [r"\bkafka\b", r"\brabbitmq\b", r"\bredis\b", r"\bsql server\b", r"\boracle\b", r"\bpostgres(ql)?\b",
        r"\bmysql\b", r"\bmongodb\b", r"\bsoap\b", r"\bwsdl\b", r"\bgrpc\b", r"\bgraphql\b", r"\bprotobuf\b",
        r"\bkubernetes\b", r"\bdocker\b", r"\blambda\b", r"\bspring\b", r"\breact\b", r"\bangular\b",
        r"\bnode\.?js\b", r"\bc#", r"\.net\b", r"\bjava\b", r"\bmicrosservi", r"\bcron\b", r"\bapi gateway\b", r"\brest\b"]
VERDICTS = ("atende", "ajustar", "trocar", "sem medição", "sem medicao")
REQUIRED_SECTIONS = ["Contexto do projeto", "Direcionadores", "Adequação a RNF", "Modelo de capacidade",
                     "Decisões", "Padrões adotados", "Contrato", "Visão", "Dados e consistência",
                     "Segurança", "Privacidade", "Observabilidade", "Operação", "Regras arquiteturais", "Riscos arquiteturais", "Premissas"]

def section(text, title):
    """Concatena todas as seções cujo título contém o texto (título repetido não esconde conteúdo)."""
    out = []
    for p in re.split(r"(?m)^##\s+", text):
        head = p.split("\n", 1)[0]
        if title.lower() in head.lower(): out.append(p)
    return "\n".join(out)

def strip_fences(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)

def project_root(feature_dir):
    fd = feature_dir.resolve()
    if len(fd.parents) >= 3 and fd.parents[1].name == "docs":
        return fd.parents[2]
    return Path.cwd()

def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    spec_p, arch_p, req_p = d / "02-spec.md", d / "03-architecture.md", d / "01-requirements.md"
    if not spec_p.exists() or not arch_p.exists():
        print("Faltam 02-spec.md e/ou 03-architecture.md em", d); sys.exit(2)
    spec = spec_p.read_text(encoding="utf-8")
    arch = arch_p.read_text(encoding="utf-8")
    root = project_root(d)
    fails, notes = [], []
    arch_lines = arch.splitlines()

    # H1 decisões da spec
    das = sorted(set(re.findall(r"\bDA-\d+\b", section(spec, "Decisões deixadas à arquitetura"))))
    for da in das:
        rows = [l for l in arch_lines if da in l]
        if not any("decidido" in l.lower() and "ADR-" in l for l in rows):
            fails.append(f"H1 {da} sem linha 'decidido' com ADR-xxx na arquitetura.")
    if not das: notes.append("H1 a spec não lista decisões deixadas à arquitetura.")

    # H2 tecnologia na spec
    for n, line in enumerate(strip_fences(spec).splitlines(), 1):
        if line.lstrip().startswith("#") or "RC-" in line: continue
        for rx in TECH:
            m = re.search(rx, line, re.I)
            if m:
                fails.append(f"H2 spec linha {n}: tecnologia '{m.group(0)}' sem restrição RC-xxx.")
                break

    sec_rnf = section(arch, "Adequação a RNF")
    # H3, H5, H6, H7, H8 por linha de RNF
    rnfs = sorted(set(re.findall(r"^###\s+(RNF-\d+)", req_p.read_text(encoding="utf-8"), re.M))) if req_p.exists() else []
    if not req_p.exists(): notes.append("H3 01-requirements.md ausente; verificação de RNF parcial.")
    for rid in rnfs:
        rows = [l for l in sec_rnf.splitlines() if rid in l]
        if not any(any(v in l.lower() for v in VERDICTS) for l in rows):
            fails.append(f"H3 {rid} sem veredito na tabela de Adequação a RNF.")
    for l in sec_rnf.splitlines():
        if not re.search(r"RNF-\d+", l): continue
        low = l.lower()
        if not re.search(r"QAS-\d+", l):
            fails.append(f"H7 linha '{l.strip()[:50]}…' sem cenário de qualidade QAS-xxx.")
        if re.search(r"\btrocar\b", low):
            if not re.search(r"ADR-\d+", l): fails.append(f"H5 linha de RNF com 'trocar' sem ADR-xxx: {l.strip()[:50]}…")
            perfs = re.findall(r"PERF-\d+", l)
            if not perfs: fails.append(f"H5 linha de RNF com 'trocar' sem PERF-xxx: {l.strip()[:50]}…")
            for pid in sorted(set(perfs)):
                pf = d / "evidence" / "perf" / f"{pid}.md"
                if not pf.exists(): fails.append(f"H5 {pid} citado, mas {pf.relative_to(d)} não existe.")
                else:
                    for prob in perf_check(pf): fails.append(f"H5 {pid}: {prob}")
        if re.search(r"\bajustar\b", low):
            if not (re.search(r"\d{4}-\d{2}-\d{2}", l) or "prazo" in low) or "dono" not in low:
                fails.append(f"H6 linha de RNF com 'ajustar' sem dono e prazo: {l.strip()[:50]}…")
        if re.search(r"\btrocar\b|\bajustar\b", low) and not re.search(r"CAP-\d+", arch):
            fails.append("H8 veredito trocar/ajustar sem modelo de capacidade CAP-xxx no documento.")
            break

    # H4 inventário
    if "03-stack-context.md" not in arch:
        fails.append("H4 a arquitetura não cita 03-stack-context.md.")
    elif not (d / "03-stack-context.md").exists():
        fails.append("H4 03-stack-context.md citado, mas não existe na pasta da feature.")

    # H9 ADRs citadas com reversibilidade e revisão
    adr_dir = root / "docs" / "adr"
    for adr in sorted(set(re.findall(r"\bADR-\d+\b", arch))):
        f = next(iter(adr_dir.glob(f"{adr}*.md")), None) if adr_dir.exists() else None
        if not f:
            fails.append(f"H9 {adr} citada, mas não há docs/adr/{adr}*.md."); continue
        t = f.read_text(encoding="utf-8")
        if not re.search(r"Reversibilidade:\**\s*(mão única|mão dupla)", t, re.I):
            fails.append(f"H9 {adr} sem 'Reversibilidade: mão única | mão dupla'.")
        if not re.search(r"Revisão:\**\s*\d{4}-\d{2}-\d{2}", t):
            fails.append(f"H9 {adr} sem data de revisão ('Revisão: AAAA-MM-DD').")

    # H10 fitness functions
    sec_regras = section(arch, "Regras arquiteturais")
    ffs = sorted(set(re.findall(r"\bFF-\d+\b", sec_regras)))
    tests_dir = root / "tests" / "architecture"
    for ff in ffs:
        if not tests_dir.exists() or not any(ff.lower() in p.name.lower() for p in tests_dir.rglob("*")):
            fails.append(f"H10 {ff} listada, mas sem arquivo em tests/architecture/ que contenha o ID.")
    if not ffs: notes.append("H10 nenhuma regra FF-xxx declarada na seção Regras arquiteturais.")

    # H11 riscos completos
    for l in section(arch, "Riscos arquiteturais").splitlines():
        if re.search(r"\bR-\d+\b", l) and "|" in l:
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if any(not c or c.startswith("<") for c in cells):
                fails.append(f"H11 risco com campo vazio: {l.strip()[:60]}…")

    # H12 cada padrão adotado (linha de bullet ou de tabela, sem cabeçalho) cita QAS
    for l in section(arch, "Padrões adotados").splitlines():
        st = l.strip()
        is_item = st.startswith("- ") or (st.startswith("|") and not re.match(r"^\|[\s:|-]+\|$", st))
        if not is_item or re.search(r"^\|\s*(padrão|padrao)\s*\|", st, re.I):
            continue
        if not re.search(r"QAS-\d+", st):
            fails.append(f"H12 padrão sem QAS que o motive: {st[:60]}…")

    # H14 premissas com status
    prem_sec = section(arch, "Premissas")
    pres = sorted(set(re.findall(r"\bPRE-\d+\b", prem_sec)))
    for pre in pres:
        row = next((l for l in prem_sec.splitlines() if pre in l), "")
        if not re.search(r"confirmada|refutada|nao verificada|não verificada", row, re.I):
            fails.append(f"H14 {pre} sem status (confirmada, refutada ou nao verificada).")
    if not pres: notes.append("H14 nenhuma premissa PRE-xxx na seção Premissas.")

    # H13 seções obrigatórias
    for s in REQUIRED_SECTIONS:
        if not re.search(r"(?m)^##\s+.*" + re.escape(s), arch, re.I):
            fails.append(f"H13 seção obrigatória ausente: {s}")

    for n in notes: print("AVISO:", n)
    if fails:
        print("Handoff REPROVADO:")
        for f in fails: print("  -", f)
        sys.exit(1)
    print("Handoff OK: H1 a H14 atendidos.")

if __name__ == "__main__":
    main()
