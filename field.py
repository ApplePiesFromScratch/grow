"""Stage 10: the field child. Every active commitment presses toward each answer it holds with conductance
history / load; the reading is where the pressures balance: sum(g * a) / sum(g), exact. It is cut to a whole number only
by the mouth (nearest, half to even). PLAIN: every commitment presses. SELF: a commitment whose checked record has gone
negative is silenced (conductance 0)."""
import random, statistics, sys
from fractions import Fraction as Fr
import nursery

def mouth(x):
    """Nearest whole number; an exact half goes to the even neighbour (pc_mouth32 on the board)."""
    q, r = divmod(x.numerator, x.denominator)
    two_r = 2 * r
    if two_r > x.denominator or (two_r == x.denominator and q % 2):
        q += 1
    return q

class FieldChild(nursery.Child):
    def reading(self, p, q):
        num = den = Fr(0)
        for f in self.feats(p, q):
            if self.kind == "SELF" and self.R.get(f, 0) < 0:
                continue
            for a, h in self.M.get(f, {}).items():
                g = Fr(h, nursery.LOAD[f[0]])
                num += g * a
                den += g
        return num / den if den else None          # nothing presses: theta

    def answer(self, p, q):
        r = self.reading(p, q)
        return None if r is None else mouth(r)

def teach(seed, kind, D, rounds=20):
    rng = random.Random(seed)
    sheet = nursery.make_sheet(rng)
    test = random.Random(seed * 101 + 7)
    c = FieldChild(kind)
    def rnd(lay):
        for p, q in enumerate(lay):
            c.learn(p, q, c.answer(p, q), q[0] * q[1])
    for _ in range(D + 1):
        rnd(sheet)
    for s in range(1, rounds + 1):
        rnd(nursery.derange(rng, sheet))
        r, t = nursery.score_layouts(c, test, sheet, 5)
        if r == t:
            return s
    return None

def f1():
    """Exhaustive: does the field move at every step, and does each cut step at most once?"""
    bad, cases = 0, 0
    for h in range(2, 21):
        for d in range(-60, 61):
            if d == 0:
                continue
            T, A = 100, 100 + d
            prev_field = prev_arg = prev_mouth = None
            arg_changes = mouth_changes = 0
            for k in range(0, 21):
                gp, gq = Fr(k, 1), Fr(h, 2)
                field = (gq * T + gp * A) / (gq + gp)
                sp, sq = gp, gq
                arg = T if sq > sp else (A if sp > sq else None)
                m = mouth(field)
                if prev_field is not None:
                    toward = (field - prev_field) * d > 0
                    bad += not toward
                    arg_changes += arg != prev_arg
                    mouth_changes += m != prev_mouth
                prev_field, prev_arg, prev_mouth = field, arg, m
            bad += (mouth_changes > 1)
            cases += 1
            # argmax goes T -> theta (tie) -> A: one change of verdict, read as at most two transitions through the tie
            bad += arg_changes > 2
    return bad, cases

if __name__ == "__main__":
    bad, cases = f1()
    print(f"F1 {cases} cases: {bad} breaks (field moved at every step toward A; argmax and the mouth each stepped once)" if bad == 0 else f"F1 {cases} cases: {bad} breaks")
    for D in (1, 3, 9):
        for kind in ("PLAIN", "SELF"):
            got = [teach(s, kind, D) for s in range(1, 21)]
            nums = [g if g is not None else 99 for g in got]
            print(f"F{2 if kind == 'PLAIN' else 3} D {D} field {kind}: unwound after {sorted(set(g if g is not None else 'never' for g in got), key=str)} on seeds 1-20 (median {statistics.median(nums):g})")
