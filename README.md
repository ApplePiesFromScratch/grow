# grow: learning on James Pugmire's framework, built from the ground up

By James Pugmire. Formalised with Claude (Anthropic) under his direction; see [Authorship](#authorship).

A learner built the other way round from the usual one: places and conductances instead of weights, exact readings
(value; rate) instead of floats, no independent variable, θ as a named refusal, and every step read from the
relation instead of set by a constant. Each standard step of machine learning was checked first, with one question:
**is this a how, or an ought that was put first and called fundamental?**

```
python3 check.py          # every claim, each with a planted fault that must fail it (seconds)
python3 learn.py 2        # T4: the sealed read
python3 spread.py         # T6: twenty fresh seeds (about 4 minutes)
python3 grow.py 2 3 4     # G1, per seed;   python3 -c "import grow; grow.main2([2,3,4])"  for G2
```

Python 3 only. Every kill line was written and hashed into `ledger/` before its code ran (`KILL_LINES.md`, with each
amendment logged before the read it governs).

## The network

Places joined by conductances. Inputs and two bias places (potentials 0 and 10) are clamped. The free places settle
where the books close: at every free place, what flows in equals what flows out. The output is the potential read at
one free place. A **valve** conducts in one direction only and is a wall otherwise: a ReLU, as a physical part. The
edges from the 0 place are plain two-way conductances, the outlet; without an outlet no current flows (amendment 3).

## Cart before the horse: the audit

| The usual step | How or ought? | What it puts first | Here | Witness |
|---|---|---|---|---|
| Define a loss, then learn by reducing it | ought first | an error formed as an object, then sent backward | Learning is a relation between two cuts of one settling: free, and nudged toward the target. Each conductance reads only its own drop. | T1, V1 |
| Take the nudge to zero (equilibrium propagation) | a limit | an independent variable shrinking to 0 | The nudge is carried as a reading anchored at 0, β = (0; 1). One solve, no limit. | T1 |
| A learning rate, tuned | ought | a constant chosen before the relation is read | The step is an anchored ratio read from the error: move until the error's linear reading says 0. A still signal is θ: no step. | T3, T4, T6 |
| Random starting position | ought | noise presumed necessary to break symmetry | Every conductance starts equal. | T5 |
| Fix the size first, then train | ought | complexity presumed before the task asks for it | Start with no hidden places; grow only at a stall, from where demands conflict. | G1, G2 |
| Floats as the alphabet | a cut, hidden | rounding presumed harmless | Conductances are whole numbers of grains (1/1024). A fixed step below half a grain moves nothing: rates of 1/2048 and below left the error exactly at its start. | `out_seed1.txt` |
| Backpropagation as fundamental | anchor choice | one direction presumed | Its numbers come out of the two-cut reading with no backward pass. Which direction is cheap depends on where the anchor sits. | T1 |

Steps the audit lists but this build doesn't test: softmax read as probability (a sharpness cut over a ranking), a
regularisation penalty (an ought; the pattern's alternative is a conserved budget with venting), and epochs read as
time (counts of work, named).

## Results

### T1 and V1: the two-cut signal is the textbook gradient, exactly (FORCED)

Each edge's learning signal is half the rate slot of its own drop mixed with itself, read at the nudged cut. On 200
random networks it equals the gradient of ½(output − target)², computed separately by the adjoint system in plain
fractions, on 5,200 of 5,200 edges. Through valves it does the same on 6,000 of 6,000 edges, with 2,747 of 2,752 open
valves carrying a drop that is not 0. The planted fault, dropping one strip of mix, breaks it. No error is sent back:
the gradient is a reading each conductance takes of itself.

### T4, T5 and T6: the step read from the error against a tuned rate (EMPIRICAL)

T1 makes the two signals the same number, so these compare only the step. The control's rate was chosen on seed 1
from 16 down to 1/8192. Its best was 8, inside the grid.

```
chosen lr 8
seed 2 equal starting position: TWO-CUT held-out 2.051e-08, CONTROL 6.410e-06
seed 2 random starting position: TWO-CUT held-out 3.206e-07, CONTROL 4.149e-05
T6 TWO-CUT worse than CONTROL(lr 8) on 0 of 20; worse than CONTROL(own best) on 0 of 20; CONTROL(lr 8) failed on 0
S5 T6 control's held-out error over TWO-CUT's, seeds 3-22: smallest 13, geometric mean 352, largest 2959
```

- The step read from the error beat the tuned rate on 20 of 20 fresh seeds, even when the control got its best rate
  chosen on each seed's own held-out set.
- An equal starting position did better than a random one (T5, one seed).
- The anchored step is the Polyak step (1969), for a task whose smallest error is 0. Here it is read as a ratio of
  two readings, and it refuses when its divisor is still.

### G1 and G2: growing only when demands exceed what the shape supports (EMPIRICAL)

The teacher has 4 hidden places. Each student had 80 two-cut steps, read on seeds 2–21:
- **GROW** starts with none and adds a place at a stall: two steps in a row that each lower the training error by
  less than 1/16 of itself.
- **FIXED-4** has the teacher's own shape from the start.

```
S1 G1 GROW worse than FIXED-4 on 9 of 20; kept 0 places on 15 of 20
S3 NONE (0 places) worse than FIXED-4 (teacher's shape) on 10 of 20
S2 geometric mean held-out over seeds 2-21: NONE 4.968e-04, GROW 4.952e-04, GROW2 6.060e-04, FIXED-4 4.239e-04
S4 G2 GROW2 worse than FIXED-4 on 10 of 20; against G1's GROW: better 1, worse 3, same 16; function kept at every birth on 20 of 20
```

What this shows:
- **The simplest network held its own.** With no hidden places at all, it was worse than the teacher's own shape on
  exactly half the seeds. On 15 of 20 seeds learning never stalled, so nothing grew. The complexity the teacher was
  built with was not needed to match it on held-out inputs.
- **Places born with no accumulated history were inert (G1).** Every newborn place had the same starting position (1
  grain on each edge), so all of them settled at one potential (six places at 6.333 on seed 6) and got one signal.
  Identical births never become distinct.
- **G2 births carry history.** A place is born by splitting the valve where training inputs pull in opposite
  directions: the thread whose demands conflict. The split keeps the conductance (2g and 2g in series is g), so the
  function is unchanged at birth on 20 of 20 seeds (FORCED, checked). The growth now works as designed but buys no
  held-out error on this task: one seed better, three worse.

Neither growth kill line was met, each by one seed or less. These are reported as no gain, not as wins.

## Next

- **A task that needs depth.** On this teacher the shallow network suffices, so growth has nothing to do. The next
  teacher has to be one a network with no hidden places provably cannot match.
- **Forgetting as narrative reduction.** Conductance vented back to a shared budget under constraint, so the loaded
  history is kept as a reduction, not in full.
- **Whole numbers on a chip.** The two-cut step needs one solve per input, which suits an ESP32 with the grain as its
  alphabet.

## Tiers and prior art

- **Tiers.** T1, V1, V2 and the birth check are FORCED: exact, every case decided. T4, T5, T6, G1 and G2 are
  EMPIRICAL, on sealed seeds. The mapping of the useful pattern onto stall, split and birth is STIPULATED.
- **Prior art.**
  - Equilibrium propagation: Scellier and Bengio, 2017.
  - Coupled learning in physical networks: Stern, Hexner, Rocks and Liu, 2021. The two-cut rule coincides with it.
  - The Polyak step: Polyak, 1969.
  - Function-preserving growth: Net2Net, Chen, Goodfellow and Shlens, 2016.
  - Growing where error stalls: cascade-correlation, Fahlman and Lebiere, 1990.
- **What this adds.**
  - The nudge as a reading anchored at 0, so no limit is taken.
  - Every division checked for θ.
  - Conductances in whole grains, with their books.
  - Each standard step audited as a how or an ought before it was built.

## Files

| File | What |
|---|---|
| `net.py` | readings, θ, the settle, the two-cut signal, the adjoint gradient |
| `learn.py`, `spread.py` | T3 to T6 |
| `valves.py`, `grow.py` | valves, V1 and V2, G1 and G2 |
| `check.py` | the gate |
| `summarize.py` | the aggregate lines, computed from the outputs |
| `KILL_LINES.md`, `ledger/` | every kill line and amendment, sealed before its read |
| `out_*.txt` | the outputs quoted here |

## Authorship

The model is James Pugmire's: Propagation Logic (V, G, θ and the operator P/G→Q), the rate calculus with no
independent variable, de-reification, the error mechanics, relational mechanics and the useful pattern, and the
pedagogy. He built the logic and the calculus first, as an independent researcher. This build was produced with
Claude (Anthropic), working as the implementation tool under his direction. He set its question (find where a human
put the cart before the horse and called it fundamental, or added a step from an ought instead of a how), the
pattern it uses, and the correction of "starting state" to a starting position of accumulated history processed under
constraint. Full statement: [AUTHORSHIP.md](https://github.com/ApplePiesFromScratch/framework/blob/main/AUTHORSHIP.md).

MIT (see LICENSE).
