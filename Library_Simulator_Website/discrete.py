"""Discrete-mathematics helpers for the Chanakya University Library simulator."""
import math, re
from itertools import combinations, product

# ---------- Propositional logic ----------
_TOKEN = re.compile(r"<->|->|and|or|not|[pqr()~!&|]")

def _tokens(text):
    s = (text.replace("∧", "&").replace("∨", "|").replace("¬", "~")
              .replace("→", "->").replace("↔", "<->").lower())
    toks = _TOKEN.findall(s)
    if "".join(toks) != re.sub(r"\s+", "", s) or not toks:
        raise ValueError("Use only p, q, r, ~ / not, & / and, | / or, ->, <-> and brackets.")
    return toks

def parse_formula(text):
    """Return (evaluator, sorted variable list). Precedence: not > and > or > -> > <->."""
    toks, pos, names = _tokens(text), [0], set()
    def peek(): return toks[pos[0]] if pos[0] < len(toks) else None
    def eat(): pos[0] += 1; return toks[pos[0] - 1]
    def iff():
        left = imp()
        while peek() == "<->":
            eat(); right = imp(); l = left; left = (lambda l, r: lambda e: l(e) == r(e))(l, right)
        return left
    def imp():
        left = orr()
        if peek() == "->":
            eat(); right = imp(); return (lambda l, r: lambda e: (not l(e)) or r(e))(left, right)
        return left
    def orr():
        left = andd()
        while peek() in ("|", "or"):
            eat(); right = andd(); left = (lambda l, r: lambda e: l(e) or r(e))(left, right)
        return left
    def andd():
        left = nott()
        while peek() in ("&", "and"):
            eat(); right = nott(); left = (lambda l, r: lambda e: l(e) and r(e))(left, right)
        return left
    def nott():
        if peek() in ("~", "!", "not"):
            eat(); inner = nott(); return lambda e: not inner(e)
        return atom()
    def atom():
        t = peek()
        if t is None: raise ValueError("Formula ended unexpectedly.")
        if t == "(":
            eat(); inner = iff()
            if peek() != ")": raise ValueError("Missing closing bracket.")
            eat(); return inner
        if t in ("p", "q", "r"):
            eat(); names.add(t); return lambda e: e[t]
        raise ValueError(f"Unexpected symbol '{t}'.")
    f = iff()
    if pos[0] != len(toks): raise ValueError("Unexpected extra symbols.")
    return f, sorted(names)

def truth_table(formulas):
    """formulas: list of strings. Returns (vars, rows, labels) rows = (env, [values])."""
    parsed = [parse_formula(f) for f in formulas]
    names = sorted(set(v for _, vs in parsed for v in vs))
    rows = []
    for vals in product([True, False], repeat=len(names)):
        env = dict(zip(names, vals))
        rows.append((vals, [fn(env) for fn, _ in parsed]))
    return names, rows

def classify(rows, col=0):
    vals = [r[1][col] for r in rows]
    return "Tautology" if all(vals) else "Contradiction" if not any(vals) else "Contingency"

def equivalent(rows):
    return all(len(set(r[1])) == 1 for r in rows)

# ---------- Sets ----------
def set_report(A, B, U):
    A, B, U = set(A), set(B), set(U)
    return {
        "A": sorted(A), "B": sorted(B), "U": sorted(U),
        "inter": sorted(A & B), "union": sorted(A | B),
        "a_minus_b": sorted(A - B), "b_minus_a": sorted(B - A),
        "sym": sorted(A ^ B), "comp_a": sorted(U - A), "comp_b": sorted(U - B),
        "card": (len(A), len(B), len(A & B), len(A | B)),
        "jaccard": round(len(A & B) / len(A | B), 3) if A | B else 0,
        "a_sub_b": A <= B, "b_sub_a": B <= A, "disjoint": not (A & B),
        "power_a": [sorted(c) for n in range(len(A) + 1) for c in combinations(sorted(A), n)],
        "cartesian": [(a, b) for a in sorted(A) for b in sorted(B)],
        "demorgan": sorted(U - (A | B)) == sorted((U - A) & (U - B)),
    }

# ---------- Relations ----------
def relation_properties(elems, pairs):
    P, E = set(pairs), list(elems)
    refl = all((a, a) in P for a in E)
    irrefl = all((a, a) not in P for a in E)
    sym = all((b, a) in P for a, b in P)
    anti = all(not ((b, a) in P and a != b) for a, b in P)
    trans_fail = [(a, b, d) for a, b in P for c, d in P if b == c and (a, d) not in P]
    trans = not trans_fail
    return {"reflexive": refl, "irreflexive": irrefl, "symmetric": sym, "antisymmetric": anti,
            "transitive": trans, "trans_fail": trans_fail[:3],
            "equivalence": refl and sym and trans, "partial_order": refl and anti and trans,
            "matrix": [[1 if (a, b) in P else 0 for b in E] for a in E]}

# ---------- Functions ----------
def function_properties(mapping, codomain):
    """mapping: dict x -> y (a genuine function on its domain)."""
    img = list(mapping.values())
    inj = len(set(img)) == len(img)
    surj = set(img) == set(codomain)
    return {"injective": inj, "surjective": surj, "bijective": inj and surj,
            "image": sorted(set(img)), "missed": sorted(set(codomain) - set(img)),
            "collisions": sorted({y for y in img if img.count(y) > 1})}

# ---------- Counting ----------
def counting(n, k, students, active, genres):
    k = max(0, min(k, n))
    return {"n": n, "k": k, "C": math.comb(n, k), "P": math.perm(n, k), "pow": n ** k,
            "fact": math.factorial(min(n, 12)), "pigeon": math.ceil(active / students) if students else 0,
            "pigeon_genre": math.ceil(n / genres) if genres else 0}

# ---------- Induction ----------
def induction_table(limit=10, rate=5):
    return [(n, rate * n, rate * (n + 1) - rate * n) for n in range(0, limit + 1)]
