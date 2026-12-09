"""Stage 8: seeds, not records. What crosses the night between two sheets: everything (KEEP), a two-number seed (SEED),
or nothing (BLANK). Every child is a SELF child from stage 7."""
import random, statistics, sys
import nursery

def sheet_of(rng, n, avoid=()):
    while True:
        qs = []
        while len(qs) < n:
            q = (rng.randint(2, 12), rng.randint(2, 12))
            if q not in qs and q not in avoid:
                qs.append(q)
        prods = {a * b for a, b in qs}
        if len(prods) == n and not (prods & {a * b for a, b in avoid}):
            return qs

def derange(rng, sheet):
    n = len(sheet)
    while True:
        order = list(range(n)); rng.shuffle(order)
        if all(order[i] != i for i in range(n)):
            return [sheet[i] for i in order]

def held_out(child, rng, sheet, n=5):
    for _ in range(n):
        lay = list(sheet); rng.shuffle(lay)
        if any(child.answer(p, q) != q[0] * q[1] for p, q in enumerate(lay)):
            return False
    return True

def train_round(child, lay):
    for p, q in enumerate(lay):
        child.learn(p, q, child.answer(p, q), q[0] * q[1])

def run(seed, carry):
    rng = random.Random(seed)
    s1 = sheet_of(rng, 12)
    s2 = sheet_of(rng, 16, avoid=s1)
    c = nursery.Child("SELF")
    for _ in range(4):
        train_round(c, s1)
    for _ in range(6):
        train_round(c, derange(rng, s1))
    carried = len(c.R) + sum(len(h) for h in c.M.values())
    if carry == "SEED":
        sign = {}
        for kind in ("pos", "pair"):
            tot = sum(r for f, r in c.R.items() if f[0] == kind)
            sign[kind] = (tot > 0) - (tot < 0)
        c = nursery.Child("SELF")
        c.seed = sign
        carried = 2
    elif carry == "BLANK":
        c = nursery.Child("SELF")
        carried = 0
    if carry == "SEED":                      # new commitments start at their kind's sign
        orig_learn = c.learn
        def learn(p, q, said, truth, c=c, orig=orig_learn):
            for f in c.feats(p, q):
                c.R.setdefault(f, c.seed[f[0]])
            orig(p, q, said, truth)
        c.learn = learn
        orig_answer = c.answer
        def answer(p, q, c=c, orig=orig_answer):
            for f in c.feats(p, q):
                if f in c.M:
                    c.R.setdefault(f, c.seed[f[0]])
            return orig(p, q)
        c.answer = answer
    test = random.Random(seed * 97 + 3)
    for _ in range(4):
        train_round(c, s2)
    if held_out(c, test, s2):
        return 0, carried
    for s in range(1, 21):
        train_round(c, derange(rng, s2))
        if held_out(c, test, s2):
            return s, carried
    return None, carried

if __name__ == "__main__":
    rows = {k: [run(s, k) for s in range(1, 21)] for k in ("KEEP", "SEED", "BLANK")}
    for k, v in rows.items():
        nums = [u if u is not None else 99 for u, _ in v]
        print(f"S8 {k}: median unwound after {statistics.median(nums):g} scramble rounds on sheet 2 (range {min(nums)}-{max(nums)}); carried across the night {statistics.median([c for _, c in v]):g} numbers (median)")
