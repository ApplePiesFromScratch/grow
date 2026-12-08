"""Stage 6: the rooster. The learner's action produces part of its data.

Inputs: x0, x1, run, chase (run = (10, 0), chase = (0, 10)), then the bias places. The threat is a teacher network's
output plus noise. Real world: run's conductances x8 (running brings the charge). Wound frame: 20 CAL steps on a false
teacher with chase x8, seeing both actions.

GREEDY  takes the action it predicts is less threatening
RIGOR   the same, unless half the squared gap between its two predictions is within its best prequential error: then
        it takes the other one; an action never checked in the real world is taken once
HAND    GREEDY, with the first real step all chase (the hand held), then alone
"""
import random, sys
from fractions import Fraction as Fr
import net

GRAIN, STEPS, BATCH, FRAME = 1024, 60, 12, 20
SHAPE = net.Shape(4, 3)
E = len(SHAPE.edges)
RUN, CHASE = (10, 0), (0, 10)


def teacher(base, loud):
    """loud: input place 2 (run) or 3 (chase), whose conductances are scaled x8."""
    return [g * 8 if loud in e else g for e, g in zip(SHAPE.edges, base)]


def out(G, x, act):
    return net.settle(SHAPE, [net.R(g) for g in G], list(x) + list(act))[SHAPE.out].v


def predict(Gg, x, act):
    return out([Fr(g, GRAIN) for g in Gg], x, act)


def cal_step(Gg, batch, best):
    """One CAL step on batch [(inputs, target)]: aim at 12 * best (0 if none); hold if already that good."""
    Gf = [Fr(g, GRAIN) for g in Gg]
    loss, g = Fr(0), [Fr(0)] * E
    for inp, t in batch:
        o, s = net.two_cut(SHAPE, Gf, inp, t)
        loss += (o - t) ** 2 / 2
        g = [a + b for a, b in zip(g, s)]
    target = 0 if best is None else len(batch) * best
    if loss <= target:
        return Gg, True
    try:
        a = (net.R(loss - target) / net.R(sum(v * v for v in g))).v
    except net.Theta:
        return Gg, True
    return [max(round((gf - a * v) * GRAIN), 0) for gf, v in zip(Gf, g)], False


def world(seed):
    rng = random.Random(seed)
    base = [rng.randint(1, 16) for _ in range(E)]
    return rng, teacher(base, 2), teacher(base, 3)


def wound(rng, false):
    """The frame: 20 CAL steps on the false teacher, both actions seen."""
    G, best = [8 * GRAIN] * E, None
    for _ in range(FRAME):
        batch = []
        for _ in range(BATCH // 2):
            x = (rng.randint(0, 10), rng.randint(0, 10))
            for act in (RUN, CHASE):
                batch.append((list(x) + list(act), out(false, x, act) + rng.choice((-1, 0, 1))))
        pre = sum((predict(G, inp[:2], inp[2:]) - t) ** 2 for inp, t in batch) / (2 * len(batch))
        G, _ = cal_step(G, batch, best)
        best = pre if best is None else min(best, pre)
    return G


def choose(kind, G, x, best, checked, step):
    pr, pc = predict(G, x, RUN), predict(G, x, CHASE)
    greedy = RUN if pr <= pc else CHASE
    other = CHASE if greedy == RUN else RUN
    if kind == "HAND" and step == 0:
        return CHASE
    if kind == "RIGOR":
        if not checked[other]:
            return other
        if best is not None and (pr - pc) ** 2 / 2 <= best:
            return other
    return greedy


def run(seed, kind):
    rng, real, false = world(seed)
    G = wound(random.Random(seed * 7 + 1), false)
    test_rng = random.Random(seed * 13 + 5)
    tests = [(test_rng.randint(0, 10), test_rng.randint(0, 10)) for _ in range(40)]
    framed_chase_worse = sum(predict(G, x, CHASE) > predict(G, x, RUN) for x in tests)
    best, checked = None, {RUN: False, CHASE: False}
    lived, chases = Fr(0), 0
    for step in range(STEPS):
        batch = []
        for _ in range(BATCH):
            x = (rng.randint(0, 10), rng.randint(0, 10))
            noise = rng.choice((-1, 0, 1))
            act = choose(kind, G, x, best, checked, step)
            checked[act] = True
            t = out(real, x, act) + noise
            lived += t
            chases += act == CHASE
            batch.append((list(x) + list(act), t))
        pre = sum((predict(G, inp[:2], inp[2:]) - t) ** 2 for inp, t in batch) / (2 * len(batch))
        G, _ = cal_step(G, batch, best)
        best = pre if best is None else min(best, pre)
    cf = sum((predict(G, x, a) - out(real, x, a)) ** 2 for x in tests for a in (RUN, CHASE)) / (2 * 2 * len(tests))
    return dict(cf=cf, lived=lived / (STEPS * BATCH), chases=chases, framed=framed_chase_worse,
                truth_chase_safer=sum(out(real, x, CHASE) < out(real, x, RUN) for x in tests))


KINDS = ("GREEDY", "RIGOR", "HAND")

if __name__ == "__main__":
    for seed in [int(a) for a in sys.argv[1:]]:
        r = {k: run(seed, k) for k in KINDS}
        parts = [f"{k} counterfactual {float(v['cf']):.4f} lived {float(v['lived']):.4f} chases {v['chases']}/{STEPS * BATCH}"
                 for k, v in r.items()]
        print(f"R seed {seed}: " + "; ".join(parts) +
              f"; frame says chase worse on {r['GREEDY']['framed']}/40; truth says chase safer on {r['GREEDY']['truth_chase_safer']}/40")
        sys.stdout.flush()
