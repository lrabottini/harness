#!/usr/bin/env python3
"""Estimativa estática de complexidade (Big O) a partir de hunks de diff. Heurística: não substitui medição.

Representação: complexidade = n^k · (log n)^l, com (k, l). Ordem: lexicográfica em (k, l), exponencial = (99, 0).
Operações avaliadas por posição no código: laços aninhados (cada laço de iteração linear soma 1 a k; laço com
halving soma log), varredura linear dentro de laço (Contains, IndexOf, includes, in lista), ordenação (n log n),
concatenação de string em laço, consulta por iteração (N+1), recursão com duas chamadas próprias (2^n).

Uso como módulo: from complexidade import parse_hunks, estimate_functions, rank, label
"""
import sys as _sys_utf8
for _s in (_sys_utf8.stdout, _sys_utf8.stderr):  # saída em UTF-8 em qualquer SO (o console do Windows usa cp1252 por padrão)
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import re

RANK_LABEL = {(0, 0): "O(1)", (0, 1): "O(log n)", (1, 0): "O(n)", (1, 1): "O(n log n)", (2, 0): "O(n²)",
              (2, 1): "O(n² log n)", (3, 0): "O(n³)", (99, 0): "O(2^n)"}
LOOP = re.compile(r"\b(for|foreach|while)\b|\.(forEach|map|filter|reduce)\(")
HALVING = re.compile(r"//=\s*2|>>=?\s*1|/=\s*2|\bmid\w*\s*=|\bmeio\w*\s*=|Math\.Log|Math\.log|math\.log")
LINEAR_OP = re.compile(r"\.(Contains|IndexOf|Remove|RemoveAt|Insert|Any|Where|Distinct|Except|Intersect|GroupBy)\(|"
                       r"\.(includes|indexOf|find|splice)\(|\.(count|index)\(|\bif\b.*\bin\s+\w+\s*:")
SORT_OP = re.compile(r"\.(Sort|OrderBy|OrderByDescending|sort|sorted)\(|Array\.sort|Collections\.sort")
CONCAT_OP = re.compile(r"\+=\s*['\"]|\+=\s*\$?\"")
DB_OP = re.compile(r"\.(Find|First|FirstOrDefault|Single|Query|Select|execute|find|query|fetch)\w*\(")
FUNC_HEADERS = [
    re.compile(r"^\s*def\s+(\w+)\s*\("),
    re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\("),
    re.compile(r"^func\s+(?:\([^)]*\)\s*)?(\w+)\s*\("),
    re.compile(r"^\s*(?:(?:public|private|protected|internal|static|async|override|virtual|final|synchronized)\s+)+[\w<>\[\],.?]+\s+(\w+)\s*\([^;]*$"),
    re.compile(r"^\s*(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(.*\)\s*=>"),
]

def parse_hunks(diff_text):
    """Retorna {arquivo: [hunk]} com hunk = [(texto, adicionada)] do lado novo (contexto + adicionadas)."""
    out, cur, hunk = {}, None, None
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            p = line[4:].strip().removeprefix("b/")
            cur = None if p == "/dev/null" else p
            if cur: out.setdefault(cur, [])
            hunk = None
        elif line.startswith("@@"):
            hunk = []
            if cur: out[cur].append(hunk)
        elif hunk is not None and cur:
            if line.startswith("+") and not line.startswith("+++"):
                hunk.append((line[1:], True))
            elif line.startswith(" "):
                hunk.append((line[1:], False))
    return out

def _indent(s):
    return len(s) - len(s.lstrip(" \t"))

def _strip_comment(s):
    return re.sub(r"(//|#).*$", "", s)

def _header_name(line):
    for rx in FUNC_HEADERS:
        m = rx.match(line)
        if m: return m.group(1)
    return None

def _body(lines, i):
    """Índices (início, fim) do corpo da função que começa em lines[i]."""
    name_line = lines[i][0]
    if re.match(r"^\s*def\s+", name_line):  # python por indentação
        base = _indent(name_line)
        j = i + 1
        while j < len(lines) and (lines[j][0].strip() == "" or _indent(lines[j][0]) > base):
            j += 1
        return i, j
    depth, started, j = 0, False, i
    while j < len(lines):
        for ch in _strip_comment(lines[j][0]):
            if ch == "{":
                depth += 1; started = True
            elif ch == "}":
                depth -= 1
        if started and depth <= 0:
            return i, j + 1
        j += 1
    return i, len(lines)

def _analyse_body(body):
    """Varre o corpo e devolve (rank, razões). Cada posição pode somar custo de operação ou laço."""
    best = (0, 0)
    razoes = []
    stack = []  # cada laço: (tipo 'lin' ou 'log', indent-ou-profundidade)
    depth = 0
    has_halving_in_loop = {}
    base_indent = _indent(body[0][0]) if body else 0
    # pré-cálculo: laços que contêm halving
    loops_idx = [k for k, (t, _) in enumerate(body) if LOOP.search(_strip_comment(t))]
    for k in loops_idx:
        t_ind = _indent(body[k][0])
        is_log = False
        for m in range(k + 1, min(len(body), k + 12)):
            if _indent(body[m][0]) <= t_ind and body[m][0].strip():
                break
            if HALVING.search(_strip_comment(body[m][0])):
                is_log = True; break
        has_halving_in_loop[k] = is_log
    for k, (text, added) in enumerate(body):
        code = _strip_comment(text)
        py = bool(re.match(r"^\s*(def|for|while|if|elif|else|return|try|except|with)\b", text)) or (text.strip() and not "{" in text and not "}" in text)
        # desempilha laços que terminaram
        while stack:
            kind, marca = stack[-1]
            ended = (_indent(text) <= marca and text.strip()) if isinstance(marca, int) and py_mode(body) else (depth < marca)
            if ended: stack.pop()
            else: break
        if LOOP.search(code):
            kind = "log" if has_halving_in_loop.get(k) else "lin"
            marca = _indent(text) if py_mode(body) else depth
            stack.append((kind, marca))
        k_lin = sum(1 for kd, _ in stack if kd == "lin")
        l_log = 1 if any(kd == "log" for kd, _ in stack) else 0
        pos = (k_lin, l_log)
        best = max(best, pos)
        if LINEAR_OP.search(code) and stack:
            cand = (k_lin + 1, l_log); best = max(best, cand)
            razoes.append(f"varredura linear dentro de laço (linha {k+1}): " + code.strip()[:60])
        elif SORT_OP.search(code) and stack:
            best = max(best, (k_lin + 1, 1)); razoes.append(f"ordenação dentro de laço (linha {k+1})")
        elif CONCAT_OP.search(code) and stack:
            best = max(best, (k_lin + 1, l_log)); razoes.append(f"concatenação de string em laço (linha {k+1})")
        elif DB_OP.search(code) and stack:
            best = max(best, (k_lin + 1, l_log)); razoes.append(f"consulta por iteração, possível N+1 (linha {k+1})")
        if not py_mode(body):
            depth += code.count("{") - code.count("}")
    return best, razoes

def py_mode(body):
    return bool(body) and bool(re.match(r"^\s*def\s+", body[0][0])) or (bool(body) and not any("{" in t or "}" in t for t, _ in body))

def estimate_functions(hunks):
    """Estima a complexidade das funções que têm linhas adicionadas. Retorna lista de dicts."""
    out = []
    for hunk in hunks:
        lines = list(hunk)
        i = 0
        while i < len(lines):
            name = _header_name(lines[i][0])
            if not name:
                i += 1; continue
            a, b = _body(lines, i)
            body = lines[a:b]
            if any(added for _, added in body):
                rank_pair, razoes = _analyse_body(body)
                recursao = sum(len(re.findall(rf"\b{re.escape(name)}\s*\(", t)) for t, _ in body[1:])
                if recursao >= 2:
                    rank_pair = (99, 0); razoes.append(f"duas ou mais chamadas recursivas a {name}: possível O(2^n)")
                elif recursao == 1:
                    razoes.append(f"recursão simples em {name}: a complexidade depende da profundidade; medir")
                out.append({"funcao": name, "complexidade": RANK_LABEL.get(rank_pair, f"O(n^{rank_pair[0]})"),
                            "rank": rank_pair, "razoes": razoes, "linhas": len(body)})
            i = max(b, i + 1)
    return out

def parse_label(txt):
    """Converte 'O(n log n)', 'O(n^2)', 'O(n²)' etc. em (k, l). Retorna None se não reconhecer."""
    s = txt.strip().replace(" ", "").replace("**", "").lower()
    s = s.replace("²", "^2").replace("³", "^3").replace("ⁿ", "^n")
    if "2^n" in s: return (99, 0)
    if s in ("o(1)",): return (0, 0)
    if s in ("o(logn)", "o(log(n))", "o(log2n)"): return (0, 1)
    if s in ("o(n)",): return (1, 0)
    if s in ("o(nlogn)", "o(nlog(n))", "o(n*logn)", "o(nlog2n)"): return (1, 1)
    m = re.fullmatch(r"o\(n\^(\d)\)", s)
    if m: return (int(m.group(1)), 0)
    m = re.fullmatch(r"o\(n\^(\d)\*?log\(?n\)?\)", s)
    if m: return (int(m.group(1)), 1)
    return None

def rank_str(pair):
    return RANK_LABEL.get(pair, f"O(n^{pair[0]})")

if __name__ == "__main__":
    import sys
    diff = open(sys.argv[1], encoding="utf-8").read()
    for arq, hunks in parse_hunks(diff).items():
        for f in estimate_functions(hunks):
            print(f"{arq} · {f['funcao']}: {f['complexidade']}")
            for r in f["razoes"]: print(f"   - {r}")
