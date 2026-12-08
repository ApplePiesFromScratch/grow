"""Stage 4: no learning constant. Valves both ways; the pattern's step share; growth where drag exceeds support.

LEARNER-M, each step:
  per input, the two-cut signal s_k on every conductance; g = sum s_k; Loss = sum 1/2 (output - target)^2
  alpha = Loss / sum g^2                                 (anchored; THETA if still)
  c = |alpha g|                                          the move the context asks for now
  L = total distance this conductance has moved so far   its loaded history
  D = alpha (sum |s_k| - |sum s_k|)                      drag: per-input demands that cancel
  share = c / (c + L + D)                                (THETA, a still divisor: share 0)
  alpha' = Loss / sum g (share g)                        (anchored again along the shaped direction)
  move = -alpha' share g, rounded to grains, stopped at the wall (0)
Growth, after the step: at the valve with the most drag, if D > c + L, split it (function kept at birth); the halves
inherit its L. At most one birth per step; at most 8 hidden places (a compute bound).
"""
import random, sys
from fractions import Fraction as Fr
import net, valves, grow

GRAIN, STEPS, BOUND = grow.GRAIN, 80, 8


def edges_both(order):
    out = []
    for p, q in valves.edges(order):
        out.append((p, q))
        if p != "b0":
            out.append((q, p))
    return out


def task(seed, n_train=12, n_test=40):
    """Redesign 1: the rule target median(x0, x1, m), m drawn per seed from 2..8."""
    rng = random.Random(seed)
    m = rng.randint(2, 8)
    data = []
    for _ in range(n_train + n_test):
        x = [rng.randint(0, 10) for _ in range(2)]
        data.append((x, Fr(sorted([x[0], x[1], m])[1])))
    return m, data[:n_train], data[n_train:], 0


def task_random_teacher(seed, n_train=12, n_test=40):
    """The first B teacher (failed its instrument check): random both-way valves, conductances 0..16."""
    rng = random.Random(seed)
    T = {e: rng.randint(0, 16) for e in edges_both(valves.places(2, 4))}
    skipped = 0
    def draw():
        nonlocal skipped
        while True:
            x = [rng.randint(0, 10) for _ in range(2)]
            try:
                return x, valves.settle(T, x)[0]["o"]
            except net.Theta:
                skipped += 1
    data = [draw() for _ in range(n_train + n_test)]
    return T, data[:n_train], data[n_train:], skipped


def start(n_hidden, g=8 * GRAIN):
    return {e: g for e in edges_both(valves.places(2, n_hidden))}


def split(Gg, e, L=None):
    """a -> b (g) becomes a -> h (2g), h -> b and b -> h (2g each). h gets 0-grain links both ways to every other
    place (two-way from b0). h is the last hidden place. Halves inherit the parent's loaded history."""
    a, b = e
    order = valves.order_of(Gg)
    hidden = [s for s in order if s[0] == "h"]
    h = f"h{(valves.hkey(hidden[-1]) + 1) if hidden else 0}"
    new = dict(Gg)
    g = new.pop(e)
    new[(a, h)] = new[(h, b)] = new[(b, h)] = 2 * g
    for s in order:
        if s in (a, b):
            continue
        if s == "b0":
            new.setdefault(("b0", h), 0)
        else:
            new.setdefault((s, h), 0)
            new.setdefault((h, s), 0)
    if L is not None:
        l = L.pop(e, Fr(0))
        for k in new:
            L.setdefault(k, Fr(0))
        L[(a, h)] = L[(h, b)] = L[(b, h)] = l
    return new, h


FLOATED = [0]       # inputs refused because a place had nothing to settle against (THETA), counted


def signals(Gg, train):
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    loss, per = Fr(0), []
    for x, t in train:
        try:
            o, s, _ = valves.two_cut(G, x, t)
        except net.Theta:
            FLOATED[0] += 1
            continue
        loss += (o - t) ** 2 / 2
        per.append(s)
    return G, loss, per


def step_m(Gg, L, train):
    G, loss, per = signals(Gg, train)
    g = {e: sum(s[e] for s in per) for e in G}
    ab = {e: sum(abs(s[e]) for s in per) for e in G}
    try:
        a = (net.R(loss) / net.R(sum(v * v for v in g.values()))).v
    except net.Theta:
        return Gg, dict(refused=True, frozen=0, c={}, D={})
    c = {e: abs(a * g[e]) for e in G}
    D = {e: a * (ab[e] - abs(g[e])) for e in G}
    share = {}
    for e in G:
        try:
            share[e] = (net.R(c[e]) / net.R(c[e] + L[e] + D[e])).v
        except net.Theta:
            share[e] = Fr(0)
    try:
        a2 = (net.R(loss) / net.R(sum(g[e] * share[e] * g[e] for e in G))).v
    except net.Theta:
        return Gg, dict(refused=True, frozen=0, c=c, D=D)
    new, frozen = {}, 0
    for e in G:
        w = round((G[e] - a2 * share[e] * g[e]) * GRAIN)
        w = max(w, 0)
        frozen += (w == Gg[e]) and g[e] != 0
        L[e] += abs(Fr(w - Gg[e], GRAIN))
        new[e] = w
    return new, dict(refused=False, frozen=frozen, c=c, D=D)


def run_m(train, steps=STEPS):
    G = start(0)
    L = {e: Fr(0) for e in G}
    births, refused, frozen, moves = [], 0, 0, 0
    for s in range(steps):
        G, info = step_m(G, L, train)
        refused += info["refused"]; frozen += info["frozen"]; moves += len(G)
        if info["D"]:
            cand = [e for e in info["D"] if valves.is_valve(e) and e in G and G[e] > 0]
            e = max(cand, key=lambda k: info["D"][k])
            if info["D"][e] > info["c"][e] + L[e] and sum(p[0] == "h" for p in valves.order_of(G)) < BOUND:
                G, _ = split(G, e, L)
                births.append((s + 1, f"{e[0]}>{e[1]}"))
    return G, dict(births=births, refused=refused, frozen=frozen, moves=moves)


def run_grow2(train, steps=STEPS):
    """The anchored step and G2's global stall rule (two steps each lowering the training error by less than 1/16 of
    itself), births by the same split as LEARNER-M, at the valve with the most conflict."""
    G, stalls, births, refused, last = start(0), 0, [], 0, None
    last = grow.err(G, train)
    for s in range(steps):
        G, ref, _, _ = grow.step(G, train)
        refused += ref
        now = grow.err(G, train)
        stalls = stalls + 1 if (ref or last - now < grow.STALL * last) else 0
        last = now
        if stalls >= 2 and sum(p[0] == "h" for p in valves.order_of(G)) < BOUND:
            c = grow.conflicts(G, train)
            best = max(c.values(), default=0)
            if best > 0:
                e = next(k for k in G if c.get(k) == best)
                G, _ = split(G, e)
                births.append((s + 1, f"{e[0]}>{e[1]}"))
                last = grow.err(G, train)
            stalls = 0
    return G, dict(births=births, refused=refused)


def run_fixed(train, n_hidden, steps=STEPS):
    G, refused = start(n_hidden), 0
    for _ in range(steps):
        G, ref, _, _ = grow.step(G, train)
        refused += ref
    return G, refused


def err_refusing(Gg, data):
    """Held-out error over the inputs the network settles, and how many it refuses (THETA: a floating place)."""
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    s, n, ref = Fr(0), 0, 0
    for x, t in data:
        try:
            s += (valves.settle(G, x)[0]["o"] - t) ** 2
            n += 1
        except net.Theta:
            ref += 1
    return (s / (2 * n) if n else None), ref


def places_of(G):
    return sum(p[0] == "h" for p in valves.order_of(G))


if __name__ == "__main__":
    mode = sys.argv[1]
    seeds = [int(a) for a in sys.argv[2:]]
    for seed in seeds:
        T, train, test, skipped = task(seed)
        if mode == "instrument":
            Gn, _ = run_fixed(train, 0)
            Gf, _ = run_fixed(train, 4)
            en, ef = grow.err(Gn, test), grow.err(Gf, test)
            print(f"B1 seed {seed}: NONE held-out {float(en):.3e}; FIXED-4 {float(ef):.3e}; NONE over FIXED-4 "
                  f"{float(en / ef) if ef else float('inf'):.2f}; inputs with no settled teacher state skipped {skipped}")
        else:
            Gm, im = run_m(train)
            G2, i2 = run_grow2(train)
            Gf, rf = run_fixed(train, 4)
            print(f"B2 seed {seed}: LEARNER-M {float(grow.err(Gm, test)):.3e} with {places_of(Gm)} places "
                  f"(births {im['births']}); GROW2 {float(grow.err(G2, test)):.3e} with {places_of(G2)} places; "
                  f"FIXED-4 {float(grow.err(Gf, test)):.3e}; M refusals {im['refused']}; "
                  f"M conductance-steps frozen by the grain {im['frozen']} of {im['moves']}")
        sys.stdout.flush()
