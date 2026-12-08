"""K1-K5 from out_u.txt."""
import re
rows = [l for l in open("out_u.txt") if l.startswith("U seed")]
def get(l, k, w):
    return float(re.search(rf"(?:: |; ){re.escape(k)} stable ([0-9.]+) switch ([0-9.]+) late ([0-9.]+)", l).group({"stable": 1, "switch": 2, "late": 3}[w]))
def count(f):
    return sum(1 for l in rows if f(l))
n = len(rows)
k1 = count(lambda l: get(l, "LOADED", "stable") > get(l, "FLAT", "stable"))
k2 = count(lambda l: get(l, "LOADED", "switch") < get(l, "FLAT", "switch"))
k3 = count(lambda l: get(l, "VENT-LOCAL", "switch") >= get(l, "LOADED", "switch"))
k4 = count(lambda l: get(l, "VENT-LOCAL", "switch") > get(l, "VENT-DIFFUSE", "switch"))
k5 = count(lambda l: get(l, "VENT-LOCAL", "stable") > get(l, "FLAT", "stable"))
fire = lambda c: "FIRES" if c > n // 2 else "holds"
print(f"K1 LOADED stable worse than FLAT on {k1} of {n}: {fire(k1)}")
print(f"K2 LOADED switch better than FLAT on {k2} of {n}: {fire(k2)}")
print(f"K3 VENT-LOCAL switch not below LOADED on {k3} of {n}: {fire(k3)}")
print(f"K4 VENT-LOCAL switch worse than VENT-DIFFUSE on {k4} of {n}: {fire(k4)}")
print(f"K5 VENT-LOCAL stable worse than FLAT on {k5} of {n}: {fire(k5)}")
for k in ("FLAT", "LOADED", "VENT-DIFFUSE", "VENT-LOCAL"):
    st = sum(get(l, k, "stable") for l in rows) / n; sw = sum(get(l, k, "switch") for l in rows) / n; la = sum(get(l, k, "late") for l in rows) / n
    print(f"M {k}: mean over seeds, stable {st:.4f}, switch {sw:.4f}, late {la:.4f}")
