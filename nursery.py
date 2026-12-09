"""Stage 7: the nursery. A child built as a bias vector matrix, taught the times tables.

Commitments, for a question (a, b) at position p:
  ("pos", p)      load 1   "position p means answer A"
  ("pair", a, b)  load 2   "the pair (a, b) means answer A"
Each holds whole-number loaded history per answer. With equal support the lighter commitment reads louder:
score = history / load.

PLAIN  the highest summed score; a tie is THETA ("not yet")
VENT   PLAIN; a checked wrong answer takes one unit back from each active commitment whose top answer it was
SELF   the matrix includes itself: a self-row of each commitment's checked record (+1 held, -1 snapped); it answers
       with the active commitment whose record is best (equal records: the lighter one)
"""
import random, sys
from fractions import Fraction as Fr

THETA = None
LOAD = {"pos": 1, "pair": 2}


def make_sheet(rng):
    while True:
        qs = []
        while len(qs) < 12:
            q = (rng.randint(2, 12), rng.randint(2, 12))
            if q not in qs:
                qs.append(q)
        if len({a * b for a, b in qs}) == 12:
            return qs


class Child:
    def __init__(self, kind):
        self.kind = kind
        self.M = {}            # commitment -> {answer: history}
        self.R = {}            # self-row: commitment -> checked record
        self.laid = self.vented = 0

    def feats(self, p, q):
        return [("pos", p), ("pair", q[0], q[1])]

    def top(self, f):
        h = self.M.get(f)
        if not h:
            return THETA
        best = max(h.values())
        tops = [a for a, v in h.items() if v == best]
        return tops[0] if len(tops) == 1 and best > 0 else THETA

    def answer(self, p, q):
        fs = self.feats(p, q)
        if self.kind == "SELF":
            live = [f for f in fs if self.top(f) is not THETA]
            if not live:
                return THETA
            best = max(self.R.get(f, 0) for f in live)
            cands = [f for f in live if self.R.get(f, 0) == best]
            lightest = min(LOAD[f[0]] for f in cands)
            cands = [f for f in cands if LOAD[f[0]] == lightest]
            tops = {self.top(f) for f in cands}
            return tops.pop() if len(tops) == 1 else THETA
        score = {}
        for f in fs:
            for a, v in self.M.get(f, {}).items():
                score[a] = score.get(a, 0) + Fr(v, LOAD[f[0]])
        if not score:
            return THETA
        best = max(score.values())
        tops = [a for a, v in score.items() if v == best]
        return tops[0] if len(tops) == 1 and best > 0 else THETA

    def learn(self, p, q, said, truth):
        fs = self.feats(p, q)
        for f in fs:                                   # the self-row reads each commitment against the truth
            t = self.top(f)
            if t is not THETA:
                self.R[f] = self.R.get(f, 0) + (1 if t == truth else -1)
        if self.kind == "VENT" and said is not THETA and said != truth:
            for f in fs:
                if self.top(f) == said and self.M[f].get(said, 0) > 0:
                    self.M[f][said] -= 1
                    self.vented += 1
        for f in fs:                                   # lay the revealed answer
            self.M.setdefault(f, {})
            self.M[f][truth] = self.M[f].get(truth, 0) + 1
            self.laid += 1

    def held(self):
        return sum(sum(h.values()) for h in self.M.values())


def layout(rng, sheet):
    order = list(range(12))
    rng.shuffle(order)
    return [sheet[i] for i in order]


def score_layouts(child, rng, sheet, n):
    right = total = 0
    for _ in range(n):
        lay = layout(rng, sheet)
        for p, q in enumerate(lay):
            right += child.answer(p, q) == q[0] * q[1]
            total += 1
    return right, total


def derange(rng, sheet):
    """A scramble that moves every question off its home position."""
    while True:
        order = list(range(12))
        rng.shuffle(order)
        if all(order[i] != i for i in range(12)):
            return [sheet[i] for i in order]


def teach(seed, kind, D, wrong_per_round=0, scramble_rounds=20, deranged=False):
    rng = random.Random(seed)
    sheet = make_sheet(rng)
    test_rng = random.Random(seed * 101 + 7)
    child = Child(kind)
    fixed = list(sheet)
    unwound = None
    def round_(lay):
        bad = rng.randrange(12) if wrong_per_round else None
        for p, q in enumerate(lay):
            said = child.answer(p, q)
            truth = q[0] * q[1]
            if p == bad:                                # the teacher's error: another question's answer
                other = lay[(p + 1) % 12]
                truth = other[0] * other[1]
            child.learn(p, q, said, truth)
    for _ in range(D + 1):
        round_(fixed)
    fixed_right, _ = score_layouts_fixed(child, fixed)
    for s in range(1, scramble_rounds + 1):
        round_(derange(rng, sheet) if deranged else layout(rng, sheet))
        if unwound is None:
            r, t = score_layouts(child, test_rng, sheet, 5)
            if r == t:
                unwound = s
    final, total = score_layouts(child, random.Random(seed * 103 + 11), sheet, 10)
    return dict(unwound=unwound, final=Fr(final, total), fixed_after_drill=fixed_right,
                books=child.laid == child.held() + child.vented)


def score_layouts_fixed(child, fixed):
    right = sum(child.answer(p, q) == q[0] * q[1] for p, q in enumerate(fixed))
    return right, 12


KINDS = ("PLAIN", "VENT", "SELF")

if __name__ == "__main__":
    mode = sys.argv[1]
    seeds = [int(a) for a in sys.argv[2:]]
    if mode in ("unwind", "derange"):
        for D in (1, 3, 9):
            for seed in seeds:
                r = {k: teach(seed, k, D, deranged=(mode == "derange")) for k in KINDS}
                print(f"N D {D} seed {seed}: " + "; ".join(
                    f"{k} unwound after {v['unwound']} drill-sheet {v['fixed_after_drill']}/12 books {'shut' if v['books'] else 'OPEN'}"
                    for k, v in r.items()))
    else:
        for seed in seeds:
            r = {k: teach(seed, k, 3, wrong_per_round=1) for k in KINDS}
            print(f"N15 seed {seed}: " + "; ".join(
                f"{k} final {float(v['final']):.4f} unwound after {v['unwound']}" for k, v in r.items()))
