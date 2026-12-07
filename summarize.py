"""Aggregate lines for the README, computed from the output files."""
import re, math
gm = lambda v: math.exp(sum(map(math.log, v)) / len(v))
num = lambda pat, l: float(re.search(pat, l).group(1))
g1 = {int(re.search(r"seed (\d+)", l).group(1)): l for l in open("out_grow.txt") if l.startswith("G1")}
g2 = {int(re.search(r"seed (\d+)", l).group(1)): l for l in open("out_grow2.txt") if l.startswith("G2")}
G = [num(r"GROW held-out ([0-9.e+-]+)", l) for l in g1.values()]
F = [num(r"FIXED-4 ([0-9.e+-]+)", l) for l in g1.values()]
N = [num(r"NONE \(0 places, never grows\) ([0-9.e+-]+)", l) for l in g1.values()]
G2 = [num(r"GROW2 held-out ([0-9.e+-]+)", g2[s]) for s in g1]
print(f"S1 G1 GROW worse than FIXED-4 on {sum(a > b for a, b in zip(G, F))} of 20; kept 0 places on "
      f"{sum('with 0 places' in l for l in g1.values())} of 20")
print(f"S2 geometric mean held-out over seeds 2-21: NONE {gm(N):.3e}, GROW {gm(G):.3e}, GROW2 {gm(G2):.3e}, FIXED-4 {gm(F):.3e}")
print(f"S3 NONE (0 places) worse than FIXED-4 (teacher's shape) on {sum(a > b for a, b in zip(N, F))} of 20")
print(f"S4 G2 GROW2 worse than FIXED-4 on {sum(a > b for a, b in zip(G2, F))} of 20; against G1's GROW: better "
      f"{sum(a < b for a, b in zip(G2, G))}, worse {sum(a > b for a, b in zip(G2, G))}, same {sum(a == b for a, b in zip(G2, G))}; "
      f"function kept at every birth on {sum('kept at every birth: True' in l for l in g2.values())} of 20")
sp = [l for l in open("out_spread.txt") if l.startswith("seed")]
ratio = [num(r"CONTROL\(lr 8\) ([0-9.e+-]+)", l) / num(r"TWO-CUT ([0-9.e+-]+)", l) for l in sp]
print(f"S5 T6 control's held-out error over TWO-CUT's, seeds 3-22: smallest {min(ratio):.0f}, geometric mean {gm(ratio):.0f}, largest {max(ratio):.0f}")
