"""T6: twenty fresh seeds. TWO-CUT against the control at the seed-1 rate, and at each seed's own best rate."""
import learn, net
from fractions import Fraction as Fr

LR1 = 8
def held(G, test):
    return learn.error(G, test)

rows = []
for seed in range(3, 23):
    _, train, test = learn.task(seed)
    G, b, ref = learn.two_cut_run(learn.equal_start(), train)
    tc = held(G, test)
    Gc, _ = learn.control_run(learn.equal_start(), train, LR1)
    c1 = held(Gc, test) if Gc is not None else None
    best = None
    for lr in learn.LR_GRID:
        try:
            Gx, _ = learn.control_run(learn.equal_start(), train, float(lr))
            e = held(Gx, test) if Gx is not None else None
        except (net.Theta, OverflowError, ValueError):
            e = None
        if e is not None and (best is None or e < best[0]):
            best = (e, lr)
    rows.append((seed, tc, c1, best, b.walls, ref, b.shut(G)))
    print(f"seed {seed}: TWO-CUT {float(tc):.3e}  CONTROL(lr 8) {'failed' if c1 is None else f'{float(c1):.3e}'}  "
          f"CONTROL(own best, lr {best[1]}) {float(best[0]):.3e}  walls {b.walls} refusals {ref} books {'shut' if b.shut(G) else 'OPEN'}")
lose1 = sum(1 for r in rows if r[2] is None or r[1] > r[2]) 
lose1 = sum(1 for r in rows if r[2] is not None and r[1] > r[2])
loseb = sum(1 for r in rows if r[1] > r[3][0])
print(f"T6 TWO-CUT worse than CONTROL(lr 8) on {lose1} of 20; worse than CONTROL(own best) on {loseb} of 20; "
      f"CONTROL(lr 8) failed on {sum(1 for r in rows if r[2] is None)}")
