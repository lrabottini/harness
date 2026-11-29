#!/usr/bin/env python3
"""Linter de skills: estrutura, tamanho, passos verificáveis, recuperação de erro e integridade de links.

Uso: skill_lint.py [--root .] [--skill NOME] [--all]
Critérios (bloqueantes): frontmatter com name igual à pasta e description até 1024 caracteres; corpo até 500 linhas;
pelo menos 3 passos numerados; seção de recuperação com tabela de pelo menos 3 falhas, cada uma com ação concreta
('tente de novo' não conta); scripts e referências citados existem; nenhum .mcp.json dentro da skill.
Importantes: comando específico de SO (python3, py -3, powershell); description acima de 800 caracteres ou sem indicação de uso; sem verificação; sem Fronteira, Não faz ou
Retroalimentação; Retroalimentação sem citar harness-feedback.
Código de saída 1 se houver bloqueante."""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import argparse, re, sys
from collections import Counter
from pathlib import Path

OS_ESPECIFICO = re.compile(r"\bpython3\b|\bpy -3\b|\bpython\.exe\b|\bcmd /c\b|\bpowershell(?:\.exe)?\b", re.I)
RETRY = re.compile(r"^\s*(tente|repita|rode|execute)( o comando)?( de novo| novamente)?\.?\s*$", re.I)

def frontmatter(texto):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m: return {}, texto
    d = {}
    for l in m.group(1).splitlines():
        k = re.match(r"^([\w-]+):\s*(.*)$", l)
        if k: d[k.group(1)] = k.group(2).strip()
    return d, texto[m.end():]

def secao(corpo, padrao):
    partes = re.split(r"(?m)^##\s+", corpo)
    for p in partes:
        if re.match(padrao, p.split("\n", 1)[0], re.I): return p
    return None

def linhas_tabela(txt):
    rows = []
    for l in txt.splitlines():
        s = l.strip()
        if not s.startswith("|"): continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in cells): continue
        rows.append(cells)
    return rows

def lint(skill_dir, root):
    ach = []
    def add(p, item, msg): ach.append((p, item, msg))
    sk = skill_dir / "SKILL.md"
    if not sk.exists():
        add("bloqueante", "SKILL.md", "arquivo ausente"); return ach
    texto = sk.read_text(encoding="utf-8")
    fm, corpo = frontmatter(texto)
    nome = skill_dir.name
    if fm.get("name") != nome: add("bloqueante", "frontmatter.name", f"name ‘{fm.get('name')}’ difere da pasta ‘{nome}’")
    desc = fm.get("description", "")
    if not desc: add("bloqueante", "frontmatter.description", "description ausente")
    else:
        if len(desc) > 1024: add("bloqueante", "frontmatter.description", f"{len(desc)} caracteres (máximo 1024)")
        elif len(desc) > 800: add("importante", "frontmatter.description", f"{len(desc)} caracteres: a descrição é carregada em toda sessão; acima de 800 dilui o acionamento e custa contexto")
        if not re.search(r"\b[Uu]se\b|\b[Uu]sar\b|[Qq]uando", desc): add("importante", "frontmatter.description", "sem indicação de quando usar (ex.: 'Use ao ...'); o agente decide o acionamento por ela")
    n = len(texto.splitlines())
    if n > 500: add("bloqueante", "tamanho", f"SKILL.md com {n} linhas (máximo 500); mova o detalhe para references/")
    passos = len(re.findall(r"(?m)^\s*\d+\.\s+\S", corpo))
    if passos < 3: add("bloqueante", "passos", f"{passos} passo(s) numerado(s); mínimo 3, cada um com um objetivo")
    if not (re.search(r"`[^`]*\.(py|sh)[^`]*`", corpo) or secao(corpo, r"(Verifica|Portão)")):
        add("importante", "verificação", "nenhum comando de verificação (script .py ou .sh) nem seção de Verificação ou Portão")
    rec = secao(corpo, r"Recupera")
    if rec is None: add("bloqueante", "recuperação", "falta a seção de recuperação de falhas (tabela de sintoma, causa e ação)")
    else:
        rows = linhas_tabela(rec)
        cab, dados = (rows[0], rows[1:]) if rows else ([], [])
        if len(dados) < 3: add("bloqueante", "recuperação", f"{len(dados)} falha(s) na tabela; mínimo 3")
        for r in dados:
            acao = r[-1] if r else ""
            if RETRY.match(acao) or len(acao) < 12: add("bloqueante", "recuperação", f"ação sem conteúdo ({acao[:30]!r}): 'tente de novo' não é recuperação")
    for titulo, pad in (("Fronteira", r"Fronteira"), ("Não faz", r"N[ãa]o faz")):
        if secao(corpo, pad) is None: add("importante", titulo, f"falta a seção ‘{titulo}’")
    retro = secao(corpo, r"Retroalimenta")
    if retro is None: add("importante", "Retroalimentação", "falta a seção ‘Retroalimentação’")
    elif nome != "harness-feedback" and "harness-feedback" not in retro: add("importante", "Retroalimentação", "não cita a skill harness-feedback para registrar atrito")
    for m in sorted({x.group(0).lower() for x in OS_ESPECIFICO.finditer(corpo)}):
        add("importante", "portabilidade", f"comando específico de sistema (‘{m}’): nos exemplos use ‘python’ e deixe o interpretador para docs/instalacao.md; a skill precisa valer em qualquer SO")
    for ref in set(re.findall(r"(?<![\w./-])references/([\w.-]+\.md)", corpo)):
        if not (skill_dir / "references" / ref).exists(): add("bloqueante", f"references/{ref}", "referência citada não existe")
    for m in set(re.findall(r"(?:\.claude/skills/([\w-]+)/)?scripts/([\w-]+\.(?:py|sh))", corpo)):
        outra, arq = m
        alvos = [root / ".claude" / "skills" / outra / "scripts" / arq] if outra else [skill_dir / "scripts" / arq, root / "scripts" / arq]
        if not any(a.exists() for a in alvos): add("bloqueante", f"scripts/{arq}", "script citado não existe")
    for f in skill_dir.rglob(".mcp.json"): add("bloqueante", f.relative_to(skill_dir).as_posix(), ".mcp.json dentro da skill: servidores de ferramenta carregam todas as definições no contexto e não são permitidos em skills")
    return ach

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="."); ap.add_argument("--skill"); ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    root = Path(a.root); base = root / ".claude" / "skills"
    skills = [base / a.skill] if a.skill else sorted(p for p in base.iterdir() if p.is_dir())
    total = Counter()
    for s in skills:
        ach = lint(s, root)
        b = sum(1 for p, _, _ in ach if p == "bloqueante"); i = sum(1 for p, _, _ in ach if p == "importante")
        total["bloqueante"] += b; total["importante"] += i
        print(f"{s.name:<24} {'OK' if not ach else f'{b} bloqueante(s), {i} importante(s)'}")
        for p, item, msg in ach: print(f"    [{p}] {item}: {msg}")
    print(f"\n{len(skills)} skills · {total['bloqueante']} bloqueantes · {total['importante']} importantes")
    sys.exit(1 if total["bloqueante"] else 0)

if __name__ == "__main__":
    main()
