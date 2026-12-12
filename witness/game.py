"""Witness game, rebuilt from a peer's description (KILL_LINES.md holds the full specification, sealed first).

Exact throughout: the deck is enumerated with Fraction weights, so T* (value-optimal threshold) and T_eq (where the
frequency learner's expected drift changes sign) are computed, not sampled. Only the learner FREQ is simulated.
  python3 witness/game.py         # writes witness/out_witness.txt
"""
import math, os, random, sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
S = [F(0), F(1), F(2), F(-1), F(1, 2), F(3), F(10), F(300), F(-7, 3), F(100, 7)]
H = [F(n) for n in range(10)]


def wrap(x, M):
    y = x - M * math.floor(x / M)
    return y


def deck(p):
    """[(weight, family, f, g)], weights summing to 1; p is the share that agrees on every input."""
    ident = []
    for k in (1, 2, 3):
        ident += [("I1", lambda x: x + x, lambda x: 2 * x), ("I2", lambda x, k=k: (x + k) ** 2, lambda x, k=k: x * x + 2 * k * x + k * k),
                  ("I3", lambda x: x / 2 + x / 2, lambda x: x), ("I4", lambda x, k=k: (x - k) + k, lambda x: x)]
    fam = {
        "W1": [(lambda x, c=c: min(x, c), lambda x: x) for c in (1, 2, 3, 5, 8)],
        "W2": [(lambda x, k=k: max(x - k, 0), lambda x, k=k: x - k) for k in (1, 2, 3)],
        "W3": [(lambda x, M=M, k=k: wrap(x + k, M), lambda x, k=k: x + k) for M in (8, 16, 256) for k in (0, 1, 2, 3)],
        "W4": [(lambda x: x, lambda x: x * x)],
        "W5": [(lambda x: F(round(x)), lambda x: x)],
    }
    out = [(F(p) / len(ident), name, f, g) for name, f, g in ident]
    for name, items in fam.items():
        for f, g in items:
            out.append(((1 - F(p)) / len(fam) / len(items), name, f, g))
    assert sum(w for w, *_ in out) == 1
    return out


def first_witness(f, g, sched):
    for n, x in enumerate(sched, 1):
        if f(x) != g(x):
            return n
    return None


def score(n_witness, T, sched, c, wrong=150, right=50):
    """Outcome of OPT(T) on one pair: (score, kind)."""
    T = min(T, len(sched))
    if n_witness is not None and n_witness <= T:
        return 100 - c * n_witness, "witness"
    if n_witness is None:
        return 100 - c * T + right, "right"
    return 100 - c * T - wrong, "wrong"


def table(p, sched):
    return [(w, fam, first_witness(f, g, sched)) for w, fam, f, g in deck(p)]


def value(p, T, sched, c, wrong=150):
    return sum(w * score(n, T, sched, c, wrong)[0] for w, _, n in table(p, sched))


def t_star(p, sched, c, wrong=150):
    vals = [(value(p, T, sched, c, wrong), T) for T in range(len(sched) + 1)]
    best = max(v for v, _ in vals)
    return min(T for v, T in vals if v == best), best


def drift(p, n, sched, up=F(3, 10), down=F(1, 10)):
    tb = table(p, sched); n = min(n, len(sched))
    p_right = sum(w for w, _, k in tb if k is None)
    p_wrong = sum(w for w, _, k in tb if k is not None and k > n)
    return up * p_wrong - down * p_right


def t_eq(p, sched, up=F(3, 10), down=F(1, 10)):
    L = len(sched)
    d = [drift(p, n, sched, up, down) for n in range(L + 1)]
    for n in range(L):
        if d[n] > 0 and d[n + 1] <= 0:
            return n
    return 0 if all(x <= 0 for x in d[1:]) else L


def freq(p, sched, c, seed, rounds=600, up=0.3, down=0.1, wrong=150):
    rng = random.Random(seed)
    dk = table(p, sched)
    weights = [float(w) for w, *_ in dk]
    T = 5.0; trace = []; outcomes = {"witness": 0, "right": 0, "wrong": 0}; total = 0
    for _ in range(rounds):
        w, fam, n = rng.choices(dk, weights=weights)[0]
        s, kind = score(n, math.ceil(T), sched, c, wrong)
        outcomes[kind] += 1; total += s
        if kind == "right": T = max(0.0, T - down)
        elif kind == "wrong": T = min(float(len(sched)), T + up)
        trace.append(T)
    return trace, outcomes, total / rounds


def mean_late(p, sched, c, seeds=range(1, 6), **kw):
    vals = []; outs = {"witness": 0, "right": 0, "wrong": 0}; sc = []
    for s in seeds:
        tr, o, avg = freq(p, sched, c, s, **kw)
        vals += tr[300:]; sc.append(avg)
        for k in outs: outs[k] += o[k]
    return sum(vals) / len(vals), outs, sum(sc) / len(sc)


def main():
    L = []; say = L.append
    say("Witness game, rebuilt (KILL_LINES.md sealed first). Exact T* and T_eq; FREQ mean over rounds 301-600, seeds 1-5.")
    say("")
    grid = {}
    say(f"{'p':>5} {'c':>3} | {'T*':>3} {'value(T*)':>10} | {'T_eq':>4} | {'FREQ mean':>9} {'FREQ score':>10} {'wrong/600x5':>11}")
    for p in (F(1, 10), F(3, 10), F(1, 2), F(7, 10)):
        for c in (5, 20):
            ts, v = t_star(p, S, c); te = t_eq(p, S); m, o, sc = mean_late(p, S, c)
            grid[(p, c)] = (ts, te, m)
            say(f"{str(p):>5} {c:>3} | {ts:>3} {float(v):>10.2f} | {te:>4} | {m:>9.2f} {sc:>10.2f} {o['wrong']:>11}")
    say("")
    ts, _, m = grid[(F(1, 2), 5)]
    w1 = m < ts
    say(f"W1 (p 1/2, c 5: FREQ below T*): {'HELD' if w1 else 'KILLED'}: mean {m:.2f}, T* {ts}")
    off = {k: abs(v[2] - v[1]) for k, v in grid.items()}
    w2 = all(d <= 1 for d in off.values())
    say(f"W2 (FREQ within 1 of T_eq everywhere): {'HELD' if w2 else 'KILLED'}: largest gap {max(off.values()):.2f} at p {max(off, key=off.get)[0]}, c {max(off, key=off.get)[1]}")
    ts20, _, m20 = grid[(F(1, 2), 20)]
    w3 = m20 > ts20
    say(f"W3 (p 1/2, c 20: FREQ above T*): {'HELD' if w3 else 'KILLED'}: mean {m20:.2f}, T* {ts20}")
    moves = {p: abs(grid[(p, 20)][2] - grid[(p, 5)][2]) for p in (F(1, 10), F(3, 10), F(1, 2), F(7, 10))}
    tmoves = {p: abs(grid[(p, 20)][0] - grid[(p, 5)][0]) for p in moves}
    w4 = all(v < 1 for v in moves.values()) and any(v >= 1 for v in tmoves.values())
    say(f"W4 (FREQ blind to probe cost; T* is not): {'HELD' if w4 else 'KILLED'}: FREQ moves {', '.join(f'{v:.2f}' for v in moves.values())}; T* moves {', '.join(str(v) for v in tmoves.values())}")
    mp, op, _ = mean_late(F(1, 2), S, 5, up=0.03, wrong=15)
    w5 = mp <= 1
    say(f"W5 (plant: wrong priced 15, up-step 0.03): {'HELD' if w5 else 'KILLED'}: mean {mp:.2f}, wrong declarations {op['wrong']} of 3000")
    say("")
    say("Hand-testing schedule H (0..9), reported, not gated:")
    for c in (5,):
        tsH, vH = t_star(F(1, 2), H, c); mH, oH, scH = mean_late(F(1, 2), H, c)
        tbH = table(F(1, 2), H)
        wrongH = sum(w for w, _, k in tbH if k is not None and k > tsH)
        tbS = table(F(1, 2), S); tsS, vS = t_star(F(1, 2), S, c)
        wrongS = sum(w for w, _, k in tbS if k is not None and k > tsS)
        say(f"  p 1/2, c {c}: under H, T* {tsH}, value {float(vH):.2f}, wrong-THETA share at T* {float(wrongH):.3f}; under S, T* {tsS}, value {float(vS):.2f}, share {float(wrongS):.3f}")
        never = sorted({fam for w, fam, k in tbH if k is None and fam.startswith('W')})
        say(f"  witness families H never splits: {', '.join(never) or 'none'}")
    say("")
    say("Witness positions under S (first splitting probe, by family):")
    for fam in ("W1", "W2", "W3", "W4", "W5"):
        pos = sorted({k for w, f_, k in table(F(1, 2), S) if f_ == fam})
        say(f"  {fam}: {pos}")
    text = "\n".join(L) + "\n"
    open(os.path.join(HERE, "out_witness.txt"), "w").write(text)
    print(text)


if __name__ == "__main__":
    if "--check" in sys.argv:                # the gate: the committed output is what the code gives now
        old = open(os.path.join(HERE, "out_witness.txt")).read()
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()): main()
        new = open(os.path.join(HERE, "out_witness.txt")).read()
        ok = old == new
        print(f"witness game: output {'reproduces' if ok else 'CHANGED'}; plant line present: {'W5 (plant' in new}")
        sys.exit(0 if ok and "W5 (plant" in new else 1)
    main()
