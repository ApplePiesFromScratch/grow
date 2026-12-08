"""K6-K8 from out_u5b.txt. Each learner's name is matched whole (": NAME stable" or "; NAME stable"): the first scorer
matched "CAL stable" inside "VENT-LOCAL stable"."""
import re
rows = [l for l in open("out_u5b.txt") if l.startswith("U seed")]
def get(l, k, w):
    m = re.search(rf"(?:: |; ){re.escape(k)} stable ([0-9.]+) switch ([0-9.]+) late ([0-9.]+)", l)
    return float(m.group({"stable": 1, "switch": 2, "late": 3}[w]))
n = len(rows); fire = lambda c: "FIRES" if c > n // 2 else "holds"
k6 = sum(get(l, "CAL", "stable") > get(l, "FLAT", "stable") for l in rows)
k7 = sum(get(l, "CAL", "stable") > get(l, "LOADED", "stable") for l in rows)
k8 = sum(get(l, "CAL", "switch") > get(l, "LOADED", "switch") for l in rows)
print(f"K6 CAL stable worse than FLAT on {k6} of {n}: {fire(k6)}")
print(f"K7 CAL stable worse than LOADED on {k7} of {n}: {fire(k7)}")
print(f"K8 CAL switch worse than LOADED on {k8} of {n}: {fire(k8)}")
for k in ("FLAT", "LOADED", "VENT-DIFFUSE", "VENT-LOCAL", "CAL"):
    st, sw, la = (sum(get(l, k, w) for l in rows) / n for w in ("stable", "switch", "late"))
    print(f"M5b {k}: mean over seeds 22-41, stable {st:.4f}, switch {sw:.4f}, late {la:.4f}")
held = [int(re.search(r"CAL held (\d+)", l).group(1)) for l in rows]
print(f"M5b CAL held back on {sum(held)} of {n * 80} batches")
