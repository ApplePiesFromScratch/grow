"""Stage 9 tests on the LACE port: C1 the theta ablation, C2 one lap without laying, C3 seeds regrow structure."""
import copy, sys
from fractions import Fraction as Fr
import lace

LAP = 342          # 8192 / 24 = 341 1/3 latches: one full lap of the forgetting carry at bar 4
WARM, RESUME = 3600, 1200


def seed_state(s):
    return (0xACE1 + 7919 * s) & 0xFFFF or 1


def run(L, n):
    for _ in range(n):
        L.latch()
    return L


def jaccard(a, b):
    u = a | b
    return Fr(len(a & b), len(u)) if u else Fr(1)


def c1(s):
    w = run(lace.Lace(seed_state(s)), WARM)
    n = run(lace.Lace(seed_state(s), wall=False), WARM)
    return w.coherence(), n.coherence(), w.popcount(), n.popcount()


def c2_c3(s, ks=(0, 85, 170, 256, 342)):
    base = run(lace.Lace(seed_state(s)), WARM)
    S = base.lit_set()
    out = {}
    for k in ks:
        L = copy.deepcopy(base)
        B = copy.deepcopy(base)
        B.frame = bytearray(1024)                       # the baseline: the same headings, the glass wiped dark
        L.paused = B.paused = True
        run(L, k); run(B, k)
        dark_after_pause = L.popcount() == 0
        L.paused = B.paused = False
        run(L, RESUME); run(B, RESUME)
        out[k] = (jaccard(S, L.lit_set()), jaccard(S, B.lit_set()), dark_after_pause, L.state_text() == B.state_text())
    return out


if __name__ == "__main__":
    part = sys.argv[1]
    seeds = range(1, 21)
    if part == "c1":
        for s in seeds:
            cw, cn, pw, pn = c1(s)
            print(f"L1 seed {s}: coherence with the wall {float(cw):.3f} (lit {pw}); without {f'{float(cn):.3f}' if cn is not None else 'n/a'} (lit {pn})")
    else:
        for s in seeds:
            o = c2_c3(s)
            print(f"L3 seed {s}: " + "; ".join(
                f"k {k}: J {float(j):.3f} baseline {float(b):.3f}{' dark-after-pause' if d else ''}{' same-state' if same else ''}"
                for k, (j, b, d, same) in o.items()))
            sys.stdout.flush()


def chance(a, b):
    p, q = Fr(len(a), 8192), Fr(len(b), 8192)
    return p * q / (p + q - p * q)


def horizon(s, ts=(0, 43, 85, 170, 342, 684)):
    L = run(lace.Lace(seed_state(s)), WARM)
    S, out, done = L.lit_set(), {}, 0
    for t in ts:
        run(L, t - done); done = t
        now = L.lit_set()
        out[t] = jaccard(S, now) - chance(S, now)
    return out


def inside(s, k=85, r=85):
    base = run(lace.Lace(seed_state(s)), WARM)
    S = base.lit_set()
    L, B = copy.deepcopy(base), copy.deepcopy(base)
    B.frame = bytearray(1024)
    L.paused = B.paused = True
    run(L, k); run(B, k)
    L.paused = B.paused = False
    run(L, r); run(B, r)
    return jaccard(S, L.lit_set()), jaccard(S, B.lit_set())
