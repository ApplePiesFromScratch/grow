"""The gate: every claim with a planted fault that must make it fail. Prints one line per check and a verdict."""
import random, sys, re
from fractions import Fraction as Fr
import net, learn, valves, grow

S = learn.SHAPE

def nets(k=200):
    for s in range(k):
        rng = random.Random(s)
        yield [rng.randint(1, 16) for _ in S.edges], [rng.randint(0, 10) for _ in range(3)], rng.randint(0, 10)

def t1(k=200):
    bad = 0
    for G, x, t in nets(k):
        o1, a = net.two_cut(S, G, x, t)
        o2, b = net.adjoint(S, G, x, t)
        bad += (o1 != o2) + sum(u != w for u, w in zip(a, b))
    return bad == 0, f"{bad} of {k * len(S.edges)} edges differ"

def t1_plant():
    net.STRIPS = 1
    try:
        return t1(20)
    finally:
        net.STRIPS = 2

def t2(cut=None):
    free = S.clamped                              # the first free place: cut every edge that touches it
    cut = cut or (lambda e: free in e)
    G = [0 if cut(e) else 5 for e in S.edges]
    try:
        net.settle(S, [net.R(g) for g in G], [1, 2, 3])
        return False, "a number came out"
    except net.Theta as e:
        return True, f"THETA: {e}"

def t2_plant():
    return t2(lambda e: e == (0, S.clamped))      # only one edge cut: the place still settles

def t3_refuse():
    teacher, train, _ = learn.task(1)
    G, b, ref = learn.two_cut_run([g * learn.GRAIN for g in teacher], train, steps=3)
    return ref == 3 and G == [g * learn.GRAIN for g in teacher], f"at the teacher's own conductances: {ref} of 3 steps refused, nothing moved"

def t3_refuse_plant():
    teacher, train, _ = learn.task(1)
    G0 = [g * learn.GRAIN for g in teacher]; G0[0] += 1
    G, b, ref = learn.two_cut_run(G0, train, steps=3)
    return ref == 3 and G == G0, f"one grain off the teacher: {ref} of 3 refused"

def t3_books(tamper=False):
    _, train, _ = learn.task(1)
    G, b, _ = learn.two_cut_run(learn.random_start(1), train, steps=10)
    if tamper:
        b.moved[3] += 1
    return b.shut(G), f"start + moves = now on all {len(G)} conductances, {b.walls} stops at the wall"

def vnets(k):
    for s in range(k):
        rng = random.Random(s)
        E = valves.edges(valves.places(2, 4))
        yield {e: rng.randint(1, 16) for e in E}, [rng.randint(0, 10) for _ in range(2)], rng.randint(0, 10)

def v1(k=200):
    bad = opened = moving = 0
    for G, x, t in vnets(k):
        o1, a, z = valves.two_cut(G, x, t)
        o2, b = valves.adjoint(G, x, t)
        bad += (o1 != o2) + sum(a[e] != b[e] for e in G)
        _, op = valves.settle(G, x)
        n = sum(op[e] for e in G if valves.is_valve(e))
        opened += n; moving += n - z
    ok = bad == 0 and moving * 2 > opened
    return ok, f"{bad} of {k * 30} edges differ; open valves {opened}, of which {moving} carry a drop that is not 0"

def v1_plant():
    net.STRIPS = 1
    try:
        return v1(20)
    finally:
        net.STRIPS = 2

def v2(k=100):
    bad = 0
    for G, x, t in vnets(k):
        try:
            bad += not valves.books_close(G, x)
        except net.Theta:
            bad += 1
    return bad == 0, f"{k - bad} of {k} settled states consistent, books closed at every free place"

def v2_plant():
    valves.FORCE_OPEN = ("i0", "h0")
    try:
        return v2(50)
    finally:
        valves.FORCE_OPEN = None

def birth(half=2):
    _, train, test = grow.task(6)
    G, _ = grow.run(grow.start(0, 8 * grow.GRAIN), train, grow=False, steps=18)
    c = grow.conflicts(G, train)
    e = max(c, key=c.get)
    before = grow.outputs(G, train + test)
    G2, h = grow.split(G, e)
    if half != 2:
        for k in ((e[0], h), (h, e[1]), (e[1], h)):
            G2[k] = G2[k] // 2 * half
    after = grow.outputs(G2, train + test)
    diff = sum(a != b for a, b in zip(before, after))
    return diff == 0, f"split {e[0]}>{e[1]}: {diff} of {len(before)} outputs changed at birth"

def v1_both(k=100, strips=2):
    import grow4
    net.STRIPS = strips
    try:
        bad = n = 0
        for s in range(k):
            rng = random.Random(s)
            G = {e: rng.randint(0, 16) for e in grow4.edges_both(valves.places(2, 4))}
            x, t = [rng.randint(0, 10) for _ in range(2)], rng.randint(0, 10)
            try:
                o1, a, _ = valves.two_cut(G, x, t)
                o2, b = valves.adjoint(G, x, t)
            except net.Theta:
                continue
            n += 1
            bad += (o1 != o2) + sum(a[e] != b[e] for e in G)
        return bad == 0 and n > k // 2, f"{bad} edges differ over {n} networks with valves both ways"
    finally:
        net.STRIPS = 2

def isolation(buffered=True):
    """The median from min and max parts: with an ideal buffer between stages it is close at ratio 4096; coupled, not."""
    import grow4
    m, _, test, _ = grow4.task(1)
    def stage(edges, x):
        return valves.settle({e: Fr(g) for e, g in edges.items()}, x)[0]["o"]
    R = 4096
    vmin = lambda a, b: stage({("o", "i0"): R, ("o", "i1"): R, ("b1", "o"): 1}, [a, b])
    vmax = lambda a, b: stage({("i0", "o"): R, ("i1", "o"): R, ("b0", "o"): 1}, [a, b])
    if buffered:
        f = lambda x: vmax(vmin(x[0], x[1]), vmin(vmax(x[0], x[1]), m))
    else:   # planted: the first stage replaced by a plain blend (the average), so the plateau is lost
        f = lambda x: vmax((x[0] + x[1]) / 2, m)
    e = sum((f(x) - t) ** 2 for x, t in test) / (2 * len(test))
    return e < Fr(1, 10 ** 5), f"buffered median at ratio 4096: held-out {float(e):.3e}"

def u_books(tamper=False):
    import unwind
    b = unwind.stream(1)[:12]
    ls = {k: unwind.Learner(k) for k in ("VENT-LOCAL", "VENT-DIFFUSE")}
    for batch in b:
        for l in ls.values():
            l.step(batch, unwind.predict_error(l.G, batch))
    if tamper:
        ls["VENT-LOCAL"].vented[0] += 1
    ok = all(l.books_shut() for l in ls.values())
    vented = float(sum(sum(l.vented) for l in ls.values()))
    return ok and vented > 0, f"moved = loaded + vented on every conductance, 12 batches, {vented:.1f} vented"

def cal_holds(plant=False):
    import unwind
    batch = unwind.stream(1)[0]
    l = unwind.Learner("CAL")
    l.step(batch, unwind.predict_error(l.G, batch))
    before = list(l.G)
    if plant:
        l.best = 0
    l.step(batch, unwind.predict_error(l.G, batch))
    return l.G == before and l.held == 1, f"the same batch again, already at its best: held {l.held}, nothing moved"

def linear_gap(plant=False):
    """In the rooster world the network is linear, so the run-chase threat gap is one constant in every situation."""
    import rooster
    _, real, _ = rooster.world(1)
    if plant:   # a world with a valve would make the gap depend on the situation; here: perturb one situation's reading
        gaps = {rooster.out(real, (x0, x1), rooster.RUN) - rooster.out(real, (x0, x1), rooster.CHASE) + (x0 == 3)
                for x0 in range(0, 11, 3) for x1 in range(0, 11, 5)}
    else:
        gaps = {rooster.out(real, (x0, x1), rooster.RUN) - rooster.out(real, (x0, x1), rooster.CHASE)
                for x0 in range(0, 11, 3) for x1 in range(0, 11, 5)}
    return len(gaps) == 1, f"{len(gaps)} distinct run-chase gap(s) over 12 situations"

def hand_first(plant=False):
    import rooster
    G = [8 * rooster.GRAIN] * rooster.E
    kind = "GREEDY" if plant else "HAND"
    acts = {rooster.choose(kind, G, (x, 10 - x), None, {rooster.RUN: True, rooster.CHASE: True}, 0) for x in range(11)}
    return acts == {rooster.CHASE}, f"step 1 actions: {sorted('chase' if a == rooster.CHASE else 'run' for a in acts)}"

def self_unwinds(kind="SELF"):
    """Under derangement scrambles, SELF unwinds after exactly one round, whatever the drill."""
    import nursery
    got = [nursery.teach(s, kind, D, deranged=True)["unwound"] for s in range(1, 6) for D in (1, 9)]
    return all(u == 1 for u in got), f"{kind} unwound after {sorted(set(got))} round(s), seeds 1-5, D = 1 and 9"

def nursery_books(tamper=False):
    import nursery
    c = nursery.Child("VENT")
    rng = __import__("random").Random(3)
    sheet = nursery.make_sheet(rng)
    for r in range(6):
        lay = sheet if r < 3 else nursery.derange(rng, sheet)
        for p, q in enumerate(lay):
            c.learn(p, q, c.answer(p, q), q[0] * q[1])
    if tamper:
        c.vented += 1
    return c.laid == c.held() + c.vented and c.vented > 0, f"laid {c.laid} = held {c.held()} + vented {c.vented}"

def seed_transfers(carry="SEED"):
    """A two-number seed carries the method to a new sheet: no shortcut forms (unwound at round 0)."""
    import seeds
    got = [seeds.run(s, carry)[0] for s in range(1, 6)]
    return all(u == 0 for u in got), f"{carry} unwound at round(s) {sorted(set(got))} on sheet 2, seeds 1-5"

def field_self(kind="SELF"):
    """The field child with a self-row unwinds after exactly D + 1 rounds; without one, never."""
    import field
    got = [field.teach(s, kind, D) for s in (1, 2, 3) for D in (1, 3)]
    want = [D + 1 for s in (1, 2, 3) for D in (1, 3)]
    return got == want, f"field {kind} unwound after {got} (predicted {want})"

def quoted():
    """Every result line the README quotes is in an output file."""
    outs = "".join(open(f).read() for f in ("out_seed1.txt", "out_seed2.txt", "out_spread.txt", "out_grow.txt",
                                             "out_grow2.txt", "out_summary.txt", "out_seed2_full.txt",
                                             "out_b_diag_seed1.txt", "out_u_kills.txt", "out_u5b_kills.txt",
                                             "out_u_diag.txt", "out_r_kills.txt", "out_r_diag.txt",
                                             "out_n7b_summary.txt", "out_s8.txt", "out_l1_summary.txt",
                                             "out_l3_summary.txt", "out_l4.txt", "out_l9c.txt", "out_f10.txt",
                                             "out_f1_diag.txt", "out_a1.txt"))
    lines = re.findall(r"^(?:tune |seed |T6 |G[0-9] |chosen |S[0-9] |D[0-9] |K[0-9]+ |M5b |X[0-9] |N7b |S8 |C[0-9] |L[0-9] |L9c |F[0-9] |A[0-9] ).*$",
                       open("README.md").read(), re.M)
    miss = [l for l in lines if l not in outs]
    return not miss and len(lines) > 0, f"{len(lines)} quoted lines, {len(miss)} not in the outputs" + (f": {miss[0][:60]}" if miss else "")

def quoted_plant():
    src = open("README.md").read()
    open("README.md", "w").write(src.replace("T6 TWO-CUT worse than CONTROL(lr 8) on 0", "T6 TWO-CUT worse than CONTROL(lr 8) on 1"))
    try:
        return quoted()
    finally:
        open("README.md", "w").write(src)

CHECKS = [
    ("T1 two-cut signal = textbook gradient, exactly", t1, t1_plant),
    ("T2 a place with nothing to settle against is THETA", t2, t2_plant),
    ("T3 a still signal refuses the step", t3_refuse, t3_refuse_plant),
    ("T3 the books of conductance shut", t3_books, lambda: t3_books(True)),
    ("V1 through valves: two-cut signal = textbook gradient, exactly", v1, v1_plant),
    ("V2 every settled state is consistent and its books close", v2, v2_plant),
    ("G2 a place born by a split keeps the function exactly", birth, lambda: birth(1)),
    ("V1b valves both ways: two-cut signal = textbook gradient, exactly", v1_both, lambda: v1_both(20, 1)),
    ("D4 isolated stages compute the median", isolation, lambda: isolation(False)),
    ("U1 the books of loaded history shut (moved = loaded + vented)", u_books, lambda: u_books(True)),
    ("U2 CAL holds still when a batch is already as good as its best", cal_holds, lambda: cal_holds(True)),
    ("R1 the rooster world's action gap is one constant (linear)", linear_gap, lambda: linear_gap(True)),
    ("R2 HAND's first step is all chase (the hand held)", hand_first, lambda: hand_first(True)),
    ("N1 the self-row unwinds in one round under derangement", self_unwinds, lambda: self_unwinds("PLAIN")),
    ("N2 the nursery's books shut (laid = held + vented)", nursery_books, lambda: nursery_books(True)),
    ("S8 a two-number seed carries the method to a new sheet", seed_transfers, lambda: seed_transfers("BLANK")),
    ("F3 the field child with a self-row unwinds after D + 1 rounds", field_self, lambda: field_self("PLAIN")),
    ("Q every quoted result line is in an output file", quoted, quoted_plant),
]

if __name__ == "__main__":
    ok_all = True
    for name, f, plant in CHECKS:
        ok, why = f()
        pok, pwhy = plant()
        caught = not pok
        ok_all &= ok and caught
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {why} ({'plant caught' if caught else 'PLANT MISSED: ' + pwhy})")
    print("verdict", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)
