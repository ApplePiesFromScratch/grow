"""G1: grow places only when the learning stalls (the useful pattern's stability boundary), against a fixed shape.

Teacher: 2 inputs, 4 hidden places, valves, conductances 1..16. 12 training inputs, 40 held out.
GROW starts with 0 hidden places. Each step: the two-cut signal summed over the training inputs, the anchored ratio
alpha = L / sum(g^2) (THETA if the signal is still), conductances rounded to grains, none below 0.
Stall: two steps in a row each lowering the training error by less than 1/16 of itself (a refused step counts as a
stall). On a stall, add one hidden place before o, born with 1 grain on each of its edges, up to 6 places.
FIXED-4 has the teacher's shape from the start, every conductance 8. 80 steps each.
"""
import random, sys
from fractions import Fraction as Fr
import net, valves

GRAIN, STEPS, MAX_HIDDEN, STALL = 1024, 80, 6, Fr(1, 16)


def task(seed, n_train=12, n_test=40):
    rng = random.Random(seed)
    T = {e: rng.randint(1, 16) for e in valves.edges(valves.places(2, 4))}
    def draw():
        x = [rng.randint(0, 10) for _ in range(2)]
        return x, valves.settle(T, x)[0]["o"]
    return T, [draw() for _ in range(n_train)], [draw() for _ in range(n_test)]


def err(Gg, data):
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    return sum((valves.settle(G, x)[0]["o"] - t) ** 2 for x, t in data) / (2 * len(data))


def step(Gg, train):
    """One two-cut step. Returns the new grains, whether it refused, walls hit, valves at a zero drop."""
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    L, sig, zeros = Fr(0), {e: Fr(0) for e in G}, 0
    for x, t in train:
        o, s, z = valves.two_cut(G, x, t)
        L += (o - t) ** 2 / 2
        zeros += z
        for e in G:
            sig[e] += s[e]
    try:
        a = (net.R(L) / net.R(sum(v * v for v in sig.values()))).v
    except net.Theta:
        return Gg, True, 0, zeros
    new, walls = {}, 0
    for e in G:
        w = round((G[e] - a * sig[e]) * GRAIN)
        if w < 0:
            w, walls = 0, walls + 1
        new[e] = w
    return new, False, walls, zeros


def add_place(Gg):
    order = valves.order_of(Gg)
    k = sum(p[0] == "h" for p in order)
    h = f"h{k}"
    new = dict(Gg)
    for p in order[:-1]:
        new[(p, h)] = 1
    new[(h, "o")] = 1
    return new


def run(G0, train, grow, steps=STEPS):
    G, stalls, grown, refused, walls, zeros, last = dict(G0), 0, [], 0, 0, 0, err(G0, train)
    for s in range(steps):
        G, ref, w, z = step(G, train)
        refused += ref; walls += w; zeros += z
        now = err(G, train)
        stalls = stalls + 1 if (ref or last - now < STALL * last) else 0
        last = now
        if grow and stalls >= 2 and sum(p[0] == "h" for p in valves.order_of(G)) < MAX_HIDDEN:
            G, stalls = add_place(G), 0
            grown.append(s + 1)
            last = err(G, train)
    return G, dict(grown=grown, refused=refused, walls=walls, zeros=zeros)


def start(n_hidden, g):
    return {e: g for e in valves.edges(valves.places(2, n_hidden))}


if __name__ == "__main__":
    seeds = [int(a) for a in sys.argv[1:]] or [1]
    for seed in seeds:
        T, train, test = task(seed)
        G0e = err(start(0, 8 * GRAIN), test)
        Gg, ig = run(start(0, 8 * GRAIN), train, grow=True)
        Gf, iff = run(start(4, 8 * GRAIN), train, grow=False)
        Gz, iz = run(start(0, 8 * GRAIN), train, grow=False)
        hid = sum(p[0] == "h" for p in valves.order_of(Gg))
        print(f"G1 seed {seed}: GROW held-out {float(err(Gg, test)):.3e} with {hid} places (grown at steps {ig['grown']}); "
              f"FIXED-4 {float(err(Gf, test)):.3e}; NONE (0 places, never grows) {float(err(Gz, test)):.3e}; "
              f"start {float(G0e):.3e}; refusals {ig['refused']}/{iff['refused']}; walls {ig['walls']}/{iff['walls']}")
        sys.stdout.flush()


# ---- G2: born from the conflict, carrying history ----

def conflicts(Gg, train):
    """Per valve: (sum of positive per-input signals) x (sum of the sizes of the negative ones)."""
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    pos = {e: Fr(0) for e in G}
    neg = {e: Fr(0) for e in G}
    for x, t in train:
        _, s, _ = valves.two_cut(G, x, t)
        for e, v in s.items():
            if v > 0:
                pos[e] += v
            elif v < 0:
                neg[e] -= v
    return {e: pos[e] * neg[e] for e in G if valves.is_valve(e)}


def split(Gg, e):
    """p -> q (g) becomes p -> h (2g), h -> q and q -> h (2g each); h gets 0-grain edges from every other earlier place
    and to o. h sits in the order just before q."""
    p, q = e
    order = valves.order_of(Gg)
    hidden = [s for s in order if s[0] == "h"]
    if q == "o":
        key = (valves.hkey(hidden[-1]) + 1) if hidden else Fr(0)
    else:
        before = [valves.hkey(s) for s in hidden if valves.hkey(s) < valves.hkey(q)]
        key = ((before[-1] if before else valves.hkey(q) - 1) + valves.hkey(q)) / 2
    h = f"h{key}"
    new = dict(Gg)
    g = new.pop(e)
    new[(p, h)] = 2 * g
    new[(h, q)] = 2 * g
    new[(q, h)] = 2 * g
    for s in order:
        if s in (p, q) or (s[0] == "h" and valves.hkey(s) > key) or s == "o":
            continue
        new.setdefault((s, h), 0)
    if q != "o":
        new.setdefault((h, "o"), 0)
    return new, h


def outputs(Gg, data):
    G = {e: Fr(g, GRAIN) for e, g in Gg.items()}
    return [valves.settle(G, x)[0]["o"] for x, _ in data]


def run2(G0, train, test, steps=STEPS):
    G, stalls, grown, refused, walls, last, kept, nogrow = dict(G0), 0, [], 0, 0, err(G0, train), True, 0
    for s in range(steps):
        G, ref, w, _ = step(G, train)
        refused += ref; walls += w
        now = err(G, train)
        stalls = stalls + 1 if (ref or last - now < STALL * last) else 0
        last = now
        if stalls >= 2 and sum(p[0] == "h" for p in valves.order_of(G)) < MAX_HIDDEN:
            c = conflicts(G, train)
            best = max(c.values(), default=0)
            if best > 0:
                e = next(k for k in G if c.get(k) == best)
                before = outputs(G, train + test)
                G, h = split(G, e)
                kept &= outputs(G, train + test) == before
                grown.append((s + 1, f"{e[0]}>{e[1]}"))
                last = err(G, train)
            else:
                nogrow += 1
            stalls = 0
    return G, dict(grown=grown, refused=refused, walls=walls, kept=kept, nogrow=nogrow)


def main2(seeds):
    for seed in seeds:
        T, train, test = task(seed)
        G2, i2 = run2(start(0, 8 * GRAIN), train, test)
        hid = sum(p[0] == "h" for p in valves.order_of(G2))
        print(f"G2 seed {seed}: GROW2 held-out {float(err(G2, test)):.3e} with {hid} places "
              f"(split at {i2['grown']}); function kept at every birth: {i2['kept']}; stalls with no conflict {i2['nogrow']}; "
              f"refusals {i2['refused']}; walls {i2['walls']}")
        sys.stdout.flush()
