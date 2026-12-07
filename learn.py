"""Learning by two cuts, with the step read from the error itself.

TWO-CUT: each step settles every training input once with the nudge carried as a reading (net.two_cut). The signals
add across inputs. The step is an anchored ratio: move along the signal until the linear reading of the error says 0,
alpha = L / sum(g^2), where L = sum of 1/2 (output - target)^2. A still signal is THETA: no step.
CONTROL: the same gradient the textbook way (adjoint), in floats, times a fixed learning rate chosen on seed 1.

Conductances are whole numbers of grains (GRAIN = 1/1024), rounded after each step; none goes below 0 (it stops at
the wall, counted). The books: start + every move = now, in grains.
"""
import random
from fractions import Fraction as Fr
import net

GRAIN = 1024
SHAPE = net.Shape(3, 3)
STEPS = 40


def task(seed, n_train=12, n_test=40):
    rng = random.Random(seed)
    teacher = [rng.randint(1, 16) for _ in SHAPE.edges]
    def draw():
        x = [rng.randint(0, 10) for _ in range(SHAPE.n_in)]
        return x, net.settle(SHAPE, [net.R(g) for g in teacher], x)[SHAPE.out].v
    return teacher, [draw() for _ in range(n_train)], [draw() for _ in range(n_test)]


def error(G_grains, data):
    G = [Fr(g, GRAIN) for g in G_grains]
    return sum((net.settle(SHAPE, [net.R(g) for g in G], x)[SHAPE.out].v - t) ** 2 for x, t in data) / (2 * len(data))


class Books:
    def __init__(self, G):
        self.start, self.moved, self.walls = list(G), [0] * len(G), 0

    def move(self, G, want):
        new = []
        for i, (g, w) in enumerate(zip(G, want)):
            if w < 0:
                w, self.walls = 0, self.walls + 1
            self.moved[i] += w - g
            new.append(w)
        return new

    def shut(self, G):
        return all(s + m == g for s, m, g in zip(self.start, self.moved, G))


def two_cut_run(G0, train, steps=STEPS):
    G, books, refusals = list(G0), Books(G0), 0
    for _ in range(steps):
        Gf = [Fr(g, GRAIN) for g in G]
        L, g = Fr(0), [Fr(0)] * len(G)
        for x, t in train:
            o, s = net.two_cut(SHAPE, Gf, x, t)
            L += (o - t) ** 2 / 2
            g = [a + b for a, b in zip(g, s)]
        norm = sum(z * z for z in g)
        try:
            alpha = net.R(L) / net.R(norm)            # the anchored ratio; THETA when the signal is still
        except net.Theta:
            refusals += 1
            continue
        want = [round((gf - alpha.v * z) * GRAIN) for gf, z in zip(Gf, g)]
        G = books.move(G, want)
    return G, books, refusals


def control_run(G0, train, lr, steps=STEPS):
    G, books = list(G0), Books(G0)
    for _ in range(steps):
        Gf = [Fr(g, GRAIN) for g in G]
        g = [0.0] * len(G)
        for x, t in train:
            _, s = net.adjoint(SHAPE, Gf, x, t)
            g = [a + float(b) for a, b in zip(g, s)]
        want = [round((float(gf) - lr * z) * GRAIN) for gf, z in zip(Gf, g)]
        try:
            G = books.move(G, want)
        except (OverflowError, ValueError):
            return None, books
        if any(abs(v) > 10 ** 9 for v in G):
            return None, books
    return G, books


def equal_start():
    return [8 * GRAIN] * len(SHAPE.edges)


def random_start(seed):
    rng = random.Random(1000 + seed)
    return [rng.randint(1, 16) * GRAIN for _ in SHAPE.edges]


LR_GRID = [Fr(2) ** k for k in range(4, -14, -1)]


def tune(seed=1):
    _, train, test = task(seed)
    rows = []
    for lr in LR_GRID:
        try:
            G, _ = control_run(equal_start(), train, float(lr))
            e = error(G, test) if G is not None else None
        except (net.Theta, OverflowError, ValueError):
            e = None
        rows.append((lr, e))
    ok = [(e, lr) for lr, e in rows if e is not None]
    return rows, min(ok)[1]


if __name__ == "__main__":
    import sys
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    rows, lr = tune(1)
    for l, e in rows:
        print(f"tune seed 1: lr {l}: held-out error {'left the bounds' if e is None else f'{float(e):.6f}'}")
    print(f"chosen lr {lr}")
    _, train, test = task(seed)
    for name, start in (("equal start", equal_start()), ("random start", random_start(seed))):
        G, b, ref = two_cut_run(start, train)
        print(f"seed {seed} {name} TWO-CUT: held-out {float(error(G, test)):.6f}, train {float(error(G, train)):.6f}, "
              f"walls {b.walls}, refusals {ref}, books {'shut' if b.shut(G) else 'OPEN'}")
        G, b = control_run(start, train, float(lr))
        print(f"seed {seed} {name} CONTROL: held-out {float(error(G, test)):.6f}, train {float(error(G, train)):.6f}, "
              f"walls {b.walls}, books {'shut' if b.shut(G) else 'OPEN'}")
    print(f"seed {seed} start error: held-out {float(error(equal_start(), test)):.6f}")
