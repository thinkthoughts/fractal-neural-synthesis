"""Corrected acceptance rules for B1: axiom audit (K1, K2) and the A5 three-way rule (K3)."""
import json, re

def a5_rule(lo, hi, margin):
    """Interval [lo, hi] for infidelity(YB) - infidelity(CNOT). Lower infidelity is better."""
    if not (lo <= hi and margin > 0): raise ValueError("bad interval or margin")
    better, not_much_better = hi < 0, lo > -margin
    return "NEGLIGIBLE" if better and not_much_better else "ADVANTAGE" if better else "NO ADVANTAGE" if not_much_better else "INCONCLUSIVE"

def parse_axioms(text):
    """Every name in every `#print axioms` report. Raises on anything it cannot read in full."""
    got = {}
    for name, rest in re.findall(r"'([^'\n]+(?:'+[^'\n ]*)*)' (does not depend on any axioms|depends on axioms:\s*\[[^\]]*\])", text):
        axs = set() if rest.startswith("does not") else {a.strip() for a in rest[rest.index("[") + 1:-1].split(",")}
        if name in got or "" in axs: raise ValueError(f"unreadable or repeated report for {name}")
        got[name] = axs
    n = len(re.findall(r"depends? on (?:any )?axioms", text))
    if n != len(got): raise ValueError(f"{n} reports found, {len(got)} read")
    return got

def axiom_audit(text, registered):
    """registered: {theorem: [axioms]}. Returns a list of problems; empty means PASS."""
    try: got = parse_axioms(text)
    except ValueError as e: return [str(e)]
    bad = [f"missing {t}" for t in registered if t not in got] + [f"unregistered theorem {t}" for t in got if t not in registered]
    return bad + [f"{t}: unexpected axiom {a}" for t in got if t in registered for a in sorted(got[t] - set(registered[t]))] \
               + [f"{t}: registered axiom {a} absent" for t in got if t in registered for a in sorted(set(registered[t]) - got[t])]

def export_axioms(path):
    """Axiom declarations in a lean4export NDJSON file, by full name."""
    names, axs = {0: ""}, []
    for line in open(path):
        o = json.loads(line)
        if "in" in o:
            k = "str" if "str" in o else "num"; v = o[k]; part = v["str"] if k == "str" else str(v["i"]); pre = names[v["pre"]]; names[o["in"]] = f"{pre}.{part}" if pre else part
        elif "axiom" in o: axs.append(names[o["axiom"]["name"]])
    return axs

def export_counts(path):
    """Theorem names in an export, and the number of constants it declares."""
    names, thms, n = {0: ""}, set(), 0
    for line in open(path):
        o = json.loads(line)
        if "in" in o:
            k = "str" if "str" in o else "num"; v = o[k]; part = v["str"] if k == "str" else str(v["i"]); pre = names[v["pre"]]; names[o["in"]] = f"{pre}.{part}" if pre else part
        for k in ("def", "opaque", "axiom", "quot", "thm"): n += k in o
        if "thm" in o: thms.add(names[o["thm"]["name"]])
        if "inductive" in o: n += sum(len(o["inductive"][k]) for k in ("types", "ctors", "recs"))
    return thms, n

# ---- the 001A versions, kept to reproduce the defects
def audit_001a(text, count):
    ax = dict(re.findall(r"'(\S+)' (does not depend on any axioms|depends on axioms: \[[^\]]*\])", text))
    used = set(re.findall(r"propext|Classical\.choice|Quot\.sound|\w*sorry\w*|\w*ofReduceBool", " ".join(ax.values())))
    return len(ax) == count and used <= {"propext", "Classical.choice", "Quot.sound"}
def a5_001a(lo, hi): return hi > 0
