"""Stage 5: winding, insulation and unwinding.

A stream from teacher A, then teacher B, with noise on every target. The learner predicts each batch before training
on it (its own conclusion, checked against data it has not trained on), then takes one step.

FLAT          the anchored step along the full signal; no history
LOADED        the share c / (c + L + D): loaded history and drag slow every move (insulation)
VENT-DIFFUSE  LOADED; after two rising prequential errors in a row, every conductance gives back the same amount
VENT-LOCAL    LOADED; a conductance whose demand opposes its own history on two batches in a row gives back min(L, c),
              and its signed history shrinks by the same: only contradicted commitments are released
"""
import random, sys
from fractions import Fraction as Fr
import net

GRAIN, STEPS, SWITCH, BATCH = 1024, 80, 30, 12
SHAPE = net.Shape(3, 3)
E = len(SHAPE.edges)


def stream(seed):
    rng = random.Random(seed)
    A = [rng.randint(1, 16) for _ in range(E)]
    B = [rng.randint(1, 16) for _ in range(E)]
    batches = []
    for s in range(STEPS):
        T = A if s < SWITCH else B
        batch = []
        for _ in range(BATCH):
            x = [rng.randint(0, 10) for _ in range(3)]
            out = net.settle(SHAPE, [net.R(g) for g in T], x)[SHAPE.out].v
            batch.append((x, out + rng.choice((-1, 0, 1))))
        batches.append(batch)
    return batches


def predict_error(Gg, batch):
    G = [net.R(Fr(g, GRAIN)) for g in Gg]
    return sum((net.settle(SHAPE, G, x)[SHAPE.out].v - t) ** 2 for x, t in batch) / (2 * len(batch))


def signals(Gg, batch):
    Gf = [Fr(g, GRAIN) for g in Gg]
    loss, g, ab = Fr(0), [Fr(0)] * E, [Fr(0)] * E
    for x, t in batch:
        o, s = net.two_cut(SHAPE, Gf, x, t)
        loss += (o - t) ** 2 / 2
        g = [a + b for a, b in zip(g, s)]
        ab = [a + abs(b) for a, b in zip(ab, s)]
    return Gf, loss, g, ab


def anchored(loss, direction_dot):
    try:
        return (net.R(loss) / net.R(direction_dot)).v
    except net.Theta:
        return None


class Learner:
    def __init__(self, kind):
        self.kind = kind
        self.G = [8 * GRAIN] * E
        self.L = [Fr(0)] * E          # loaded history: distance moved, minus what was vented
        self.H = [Fr(0)] * E          # signed history
        self.moved = [Fr(0)] * E      # total distance moved, ever
        self.vented = [Fr(0)] * E
        self.opposed = [0] * E        # batches in a row this conductance's demand opposed its history
        self.rising = 0               # batches in a row the prequential error rose
        self.last = None
        self.refused = self.frozen = 0
        self.best = None              # CAL: its smallest prequential error on any earlier batch
        self.held = 0                 # CAL: batches already as good as its best (no step)

    def step(self, batch, pre):
        Gf, loss, g, ab = signals(self.G, batch)
        if self.kind == "CAL":
            target = 0 if self.best is None else BATCH * self.best
            self.best = pre if self.best is None else min(self.best, pre)
            if loss <= target:
                self.held += 1
                return
            loss = loss - target
        a = anchored(loss, sum(v * v for v in g))
        if a is None:
            self.refused += 1
            return
        if self.kind in ("FLAT", "CAL"):
            share = [Fr(1)] * E
            c = [abs(a * v) for v in g]
        else:
            c = [abs(a * v) for v in g]
            D = [a * (b - abs(v)) for b, v in zip(ab, g)]
            share = []
            for ci, Li, Di in zip(c, self.L, D):
                try:
                    share.append((net.R(ci) / net.R(ci + Li + Di)).v)
                except net.Theta:
                    share.append(Fr(0))
        a2 = anchored(loss, sum(v * s * v for v, s in zip(g, share)))
        if a2 is None:
            self.refused += 1
            return
        # unwinding happens before the move, from what this batch says
        if self.kind == "VENT-LOCAL":
            for i in range(E):
                ask = -g[i]                                   # the direction this batch asks
                opp = ask != 0 and self.H[i] != 0 and (ask > 0) != (self.H[i] > 0)
                self.opposed[i] = self.opposed[i] + 1 if opp else 0
                if self.opposed[i] >= 2:
                    v = min(self.L[i], c[i])
                    self._vent(i, v)
        if self.kind == "VENT-DIFFUSE":
            self.rising = self.rising + 1 if (self.last is not None and pre > self.last) else 0
            if self.rising >= 2:
                v = sum(min(Li, ci) for Li, ci in zip(self.L, c)) / E
                for i in range(E):
                    self._vent(i, min(v, self.L[i]))
        self.last = pre
        new = []
        for i in range(E):
            w = max(round((Gf[i] - a2 * share[i] * g[i]) * GRAIN), 0)
            d = Fr(w - self.G[i], GRAIN)
            self.frozen += (d == 0 and g[i] != 0)
            self.L[i] += abs(d)
            self.H[i] += d
            self.moved[i] += abs(d)
            new.append(w)
        self.G = new

    def _vent(self, i, v):
        if v <= 0:
            return
        self.L[i] -= v
        self.vented[i] += v
        shrink = min(v, abs(self.H[i]))
        self.H[i] -= shrink if self.H[i] > 0 else -shrink

    def books_shut(self):
        return all(m == L + v for m, L, v in zip(self.moved, self.L, self.vented))


KINDS = ("FLAT", "LOADED", "VENT-DIFFUSE", "VENT-LOCAL", "CAL")


def run(seed):
    batches = stream(seed)
    learners = {k: Learner(k) for k in KINDS}
    pre = {k: [] for k in KINDS}
    for batch in batches:
        for k, l in learners.items():
            p = predict_error(l.G, batch)
            pre[k].append(p)
            l.step(batch, p)
    return pre, learners


def mean(v):
    return sum(v) / len(v)


if __name__ == "__main__":
    for seed in [int(a) for a in sys.argv[1:]]:
        pre, ls = run(seed)
        parts = []
        for k in KINDS:
            st, sw, late = mean(pre[k][10:30]), mean(pre[k][30:50]), mean(pre[k][60:80])
            parts.append(f"{k} stable {float(st):.4f} switch {float(sw):.4f} late {float(late):.4f}")
        extra = (f"; CAL held {ls['CAL'].held}; FLAT at step 31 {float(pre['FLAT'][30]):.4f}; vented local {float(sum(ls['VENT-LOCAL'].vented)):.3f} "
                 f"diffuse {float(sum(ls['VENT-DIFFUSE'].vented)):.3f}; frozen L/VL {ls['LOADED'].frozen}/{ls['VENT-LOCAL'].frozen}; "
                 f"books {'shut' if all(l.books_shut() for l in ls.values()) else 'OPEN'}")
        print(f"U seed {seed}: " + "; ".join(parts) + extra)
        sys.stdout.flush()
