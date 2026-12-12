# grow: learning on James Pugmire's framework, built from the ground up

By James Pugmire, with Claude (Anthropic) as a research peer; see [Authorship](#authorship).

A learner built the other way round from the usual one: places and conductances instead of weights, exact readings
(value; rate) instead of floats, no independent variable, θ as a named refusal, and every step read from the
relation instead of set by a constant. Each standard step of machine learning was checked first, with one question:
**is this a how, or an ought that was put first and called fundamental?**

```
python3 check.py          # every claim, each with a planted fault that must fail it (seconds)
python3 learn.py 2        # T4: the sealed read
python3 spread.py         # T6: twenty fresh seeds (about 4 minutes)
python3 grow.py 2 3 4     # G1, per seed;   python3 -c "import grow; grow.main2([2,3,4])"  for G2
python3 unwind.py 22 23   # stage 5: the switched stream, per seed (about 9 seconds each)
python3 rooster.py 42 43  # stage 6: the rooster, per seed (about 7 seconds each)
python3 nursery.py derange 1 2 3   # stage 7: the nursery (seconds)
```

Python 3, and Lean 4.36 for `lean/` (elan installs it from `lean/lean-toolchain`). Every kill line was written and hashed into `ledger/` before its code ran (`KILL_LINES.md`, with each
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
| Random starting position | ought | noise presumed necessary to break symmetry | Every conductance starts equal, which is a constant too (see the audit below): no start is neutral. | T5, A1, A2 |
| Fix the size first, then train | ought | complexity presumed before the task asks for it | Start with no hidden places; grow only at a stall, from where demands conflict. | G1, G2 |
| Floats as the alphabet | a cut, hidden | rounding presumed harmless | Conductances are whole numbers of grains (1/1024). A fixed step below half a grain moves nothing: rates of 1/2048 and below left the error exactly at its start. | `out_seed1.txt` |
| Backpropagation as fundamental | anchor choice | one direction presumed | The two-cut reading gives the same numbers with no backward pass (T1); backpropagation takes a backward sweep over a computational graph as primitive. Which direction is cheap depends on where the anchor sits. | T1 |

Steps the audit lists but this build doesn't test: softmax read as probability (a sharpness cut over a ranking), a
regularisation penalty (an ought; the pattern's alternative is a conserved budget with venting), and epochs read as
time (counts of work, named).

## Results

### T1 and V1: the two-cut signal's numbers equal the textbook gradient's, exactly (FORCED)

Each edge's learning signal is half the rate slot of its own drop mixed with itself, read at the nudged cut. On 200
random networks it equals the gradient of ½(output − target)², computed separately by the adjoint system in plain
fractions, on 5,200 of 5,200 edges. Through valves it does the same on 6,000 of 6,000 edges, with 2,747 of 2,752 open
valves carrying a drop that is not 0. The planted fault, dropping one strip of mix, breaks it. No error is sent back:
each conductance reads its signal from itself. The adjoint system reaches the same numbers by a backward solve; the two
methods take different things as primitive.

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
- An equal starting position did better than a random one on seed 2 (T5). The constants audit below shows this rests
  on the value of the start, so it is not a general finding.
- The anchored step's outputs agree with the Polyak step (1969) on a task whose smallest error is 0. Polyak's step takes
  a gradient over real-valued weights and a known optimal value as primitive; here the step is a ratio of two readings,
  and it refuses when its divisor is still.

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

### The constants audit: the equal start

Every equal start in grow sets each conductance to 8, and every teacher draws its conductances from 1 to 16 (mean 8.5):
the equal start sits at the centre of the teacher's range, which could carry knowledge of the teacher into the learner.
Rerun at starts 1, 8 and 64 (seeds 3–12):

```
A1 start 1: TWO-CUT worse than CONTROL on 0 of 10 (CONTROL failed on 0)
A1 start 64: TWO-CUT worse than CONTROL on 0 of 10 (CONTROL failed on 0)
A2 start 1: equal start beat the random start on 2 of 10
A2 start 8: equal start beat the random start on 6 of 10
A2 start 64: equal start beat the random start on 8 of 10
```

- **The step read from the error doesn't depend on the start.** TWO-CUT beat the control at every start.
- **The fixed rate did.** Tuned at start 8, the control's held-out error grows about ten-thousandfold at starts 1 and
  64: a constant tuned in one context carries that context.
- **"Equal beats random" was the start's value, not a finding.** It went 2, 6 and 8 of 10 at the three starts. An equal
  start is a constant like any other: there is no neutral start, only a starting position with its own loaded history.

### Stage 4: no learning constant, and what depth needs (diagnostic, seed 1; no sealed read)

A fixed rate is a constant, and a constant can't shift under constraint: at a grain of 1/1024, every fixed rate of
1/2048 or smaller moved nothing at all. Stage 4 removes the remaining constants. Each conductance moves by the useful
pattern's share, c/(c + L + D):
- c is the move the context asks of it now;
- L is its loaded history, the distance it has already moved;
- D is drag, the per-input demands that cancel.

A place is born where drag exceeds what the context and history support (D > c + L), from a live conductance only, and
it inherits that conductance's history. The nearest prior art is per-parameter adaptive rates (AdaGrad, Adam).

Stages 1–3 also carried a structural ought: every valve conducted only toward later places. Stage 4 lets valves run
both ways. Two teachers in turn failed the sealed instrument check (the teacher's own shape had to beat the shallow
network on seed 1), so there is no sealed read. Stage 4 reports a structural finding instead:

```
D1 seed 1, 0 hidden, 300 anchored steps: train 1.425e-01, held-out 3.571e-01
D1 seed 1, 4 hidden, 300 anchored steps: train 1.561e-01, held-out 3.789e-01
D2 hand-built 4-place network, ratio 4096: held-out 9.878e-01
D4 isolated stages (an ideal buffer between each), ratio 16: held-out 3.483e-02
D4 isolated stages (an ideal buffer between each), ratio 256: held-out 1.639e-04
D4 isolated stages (an ideal buffer between each), ratio 4096: held-out 6.480e-07
```

- **Random teachers lie inside the shallow family.** A passive network keeps each place between the potentials around
  it, so every output is a smooth, monotone blend of its sources. Trained 300 steps, the shallow network explained all
  but about 0.03% of a random teacher's spread.
- **Depth needs isolation.** The median of x0, x1 and a level m has a plateau no shallow network can hold. Built by hand
  from min and max parts, a coupled network stays near 0.99 whatever the sharpness: each place pushes current back
  into the places feeding it, so a stage's output is never isolated from the next stage. The same parts with a buffer
  between stages compute the median, closer as the ratio sharpens. Isolate is the first move of the rate calculus.
  This passive family has no isolate, which is why depth bought nothing in stages 1–4.
- **Growth with no venting cascades.** On the median task, LEARNER-M's drag never cleared, and it grew 7 places (held-out
  0.448, against 0.285 for GROW2). As loaded history built up, shares shrank below a grain: 689 of 3,693
  conductance-steps moved nothing. This is the pattern's own prediction: when complexity builds without venting,
  reconfiguration cascades.

### Stage 5: winding, insulation and unwinding (EMPIRICAL, sealed)

A teacher winds a learner by committing it early, and the commitment protects itself. Stage 4's share is exactly that
mechanism: loaded history and drag both sit in the denominator, so the more a conductance has moved, and the more its
evidence conflicts, the less it moves. Stage 5 tests it on a stream: teacher A for 30 steps, then teacher B, with
noise of −1, 0 or +1 on every target. The learner predicts each batch before training on it, so its own conclusion is
checked every step against data it hasn't seen.

```
K1 LOADED stable worse than FLAT on 6 of 20: holds
K2 LOADED switch better than FLAT on 14 of 20: FIRES
K5 VENT-LOCAL stable worse than FLAT on 5 of 20: holds
X1 seed 1 FLAT, steps 11-30: prequential error 0.5568; the same batch after its step 0.4301; mean move per conductance 1.934 (conductances start at 8)
```

- **Loaded history buys noise resistance (K1)**, but the predicted cost, slower adaptation after the switch, did not
  appear: K2 fired.
- **Releasing contradicted commitments locally gave no clear gain over releasing them evenly** (K3 held, K4 fired, both
  within the spread between seeds).
- **Asked why K2 fired, instead of defending the design:** the anchored step aims every batch at 0 error, and noise puts
  0 out of reach. After its step a batch still sits at 0.43, above the floor of ⅓, so every step jumps. The step
  assumed a reachable perfect fit: an ought, the same one as treating truth as attainable.

**Stage 5b: anchor on the learner's own record.** CAL aims each step at its best prequential error so far (its own
checked prediction) instead of at 0, and doesn't move when a batch is already that good. No constant. Read on fresh
seeds:

```
K6 CAL stable worse than FLAT on 0 of 20: holds
K7 CAL stable worse than LOADED on 0 of 20: holds
K8 CAL switch worse than LOADED on 2 of 20: holds
M5b LOADED: mean over seeds 22-41, stable 0.5378, switch 0.5796, late 0.5731
M5b CAL: mean over seeds 22-41, stable 0.4037, switch 0.4771, late 0.4319
```

Against a floor of ⅓, CAL removes about two thirds of LOADED's error above the floor. It holds still on 6% of batches
(97 of 1,600) and moves hard when a batch is worse than its own best. Neither history shares nor venting did this. What
did it was moving the anchor from an imposed ideal to the learner's own checked record. Caveat: the best record can
only fall, so if the noise grew, the record would be too low, an insulated anchor. Venting the record is next.

### Stage 6: the rooster (EMPIRICAL, sealed)

A child runs, and the rooster chases. The chase isn't a property of the rooster or the child; it's a reading of the
coupling, and the running is part of what produces it. Every earlier learner was passive: its data arrived whatever it
did. Here the action produces the data.

The learner predicts the threat of running and of chasing, picks one, and sees only what its choice brought. Running
really brings the charge (its conductances ×8), but the learner starts wound into the opposite frame: 20 steps on a
false teacher where chasing brought the charge. There are three learners:
- GREEDY always takes the action it predicts is safer.
- RIGOR takes it unless the two predictions sit closer together than its own checked record can separate, in which
  case it tests the other one.
- HAND is GREEDY with one held-hand demonstration, a first step spent all chasing.

```
K9 GREEDY counterfactual not above RIGOR's on 8 of 20: holds
K10 RIGOR lived threat not below GREEDY's on 8 of 20: holds
K11 HAND counterfactual not below GREEDY's on 18 of 20: FIRES
X6 GREEDY: mean over seeds 42-61, error predicting RUN 1.7152, predicting CHASE 0.1034
X6 RIGOR: mean over seeds 42-61, error predicting RUN 1.4039, predicting CHASE 0.1406
X6 HAND: mean over seeds 42-61, error predicting RUN 2.6880, predicting CHASE 0.1607
```

- **Testing at the edge of its own record helped.** RIGOR had the best model and the least threat lived, on 12 of 20
  seeds each.
- **The frame mostly broke on its own.** On average GREEDY chased in 508 of 720 situations: the real threat of running
  eventually exceeded what the frame expected from chasing. The seed-1 instrument check passed on a seed where the trap
  held strongly, so the check read one strong case, not the spread.
- **One demonstration reset the action and left the abandoned action unchecked.** After its held step, HAND mostly
  chases. Its model of running then drifts through the shared conductances while it fits the chase data, and nothing
  checks it: its error predicting running is half again GREEDY's, and its whole model is worse on 18 of 20 seeds.
  Resetting the board changes what is done. Unless the old move keeps being tested, the new frame insulates in its
  turn: the believer who changes sides and keeps the same certainty.

In this world the network is linear, so the threat gap between the two actions is the same constant in every
situation, and each choice is made for a whole batch at once. A world where the gap depends on the situation needs
the isolated stages of stage 4.

### Stage 7: the nursery, a child built as a bias vector matrix (taught by Claude)

The child is a matrix of commitments over the times-tables sheet. For a question (a, b) at position p, two commitments
are active: "position p means answer A" (load 1) and "the pair (a, b) means answer A" (load 2). Each holds loaded history
from use, and with equal support the lighter one reads louder: the useful pattern's simplest-first. So when the teacher
drills one fixed sheet, the position shortcut forms, and the child gets the sheet perfect without multiplying, as a child
does. Then the teacher scrambles.

There are three children:
- PLAIN weighs commitments by use alone.
- VENT gives back history from a commitment whose answer was checked wrong.
- SELF includes itself: a self-row keeps each commitment's checked record (held or snapped), and the child reads the
  commitment that has held best. That is the matrix fed into itself.

```
N7b D 3 PLAIN: median 5 (bound 5): within; range 5-5
N7b D 3 SELF: median 1 (bound 1, exactly): within; range 1-1
N7b D 9 PLAIN: median 11 (bound 11): within; range 11-11
N7b D 9 VENT: median 5 (bound 4): ABOVE; range 4-5
N7b D 9 SELF: median 1 (bound 1, exactly): within; range 1-1
```

- **Use-weighted history insulates in proportion to the drill.** After D drill rounds, PLAIN needs D + 2 scramble
  rounds to unwind. VENT needs about half that (2.5 of 5 at D = 3, 5 of 11 at D = 9); the arithmetic predicted a third.
- **A self-row unwinds in one round, however long the drill.** It reads commitments by their checked record, not by
  their use, so one contradiction is enough. A perfect record of use is not a record of checks.
- **A partial scramble lets the shortcut survive locally.** With random scrambles, where a question sometimes lands
  back at its home position and confirms the shortcut there, every child was slower than the arithmetic (SELF took 2
  rounds, not 1). With scrambles that move every question, PLAIN and SELF match the arithmetic exactly. For a teacher,
  a scramble has to move everything, or it confirms the shortcut where it didn't.
- **Being right for a coincidental reason stops unwinding.** VENT still overshot by about one round: when a question
  lands on the same position twice in a row, the child answers right by coincidence there, and the wrong commitment
  stops being vented.
- **One wrong teacher answer per round separated nothing** (all three perfect after 20 rounds). That test needed an
  instrument check and didn't have one.

### Stage 8: seeds, not records

A night falls between two sheets: 12 questions, then 16 new ones. What crosses it? Every child is a SELF child, and they
differ only in what they carry:
- KEEP carries everything, every count and every record.
- SEED carries a seed: for each kind of commitment, the sign of its checked record, two numbers. On the new sheet, each
  new commitment starts from its kind's sign.
- BLANK carries nothing.

```
S8 KEEP: median unwound after 1 scramble rounds on sheet 2 (range 1-1); carried across the night 106 numbers (median)
S8 SEED: median unwound after 0 scramble rounds on sheet 2 (range 0-0); carried across the night 2 numbers (median)
S8 BLANK: median unwound after 1 scramble rounds on sheet 2 (range 1-1); carried across the night 0 numbers (median)
```

The seed child never forms the shortcut on the new sheet. Two numbers, "commitments of this kind held; that kind
snapped", carry the method into a context the records never saw. Its 106 numbers left KEEP no better off than BLANK,
because its records belong to questions and positions that the new sheet only partly shares. A method compressed into
a bias vector regrows the structure in a new context, and a full record doesn't. These were the first predictions in grow
computed with the coincidences counted, and they held exactly, on every seed.

### Stage 9: LACE, learning under other constraints

LACE is James Pugmire's sketch for an Arduino Uno (`lace/lace.ino`, from the chip repository). 96 headings move on a
glass of 8,192 dots under four rules:
1. A heading steps straight.
2. Where it stands, it lays a lit dot.
3. A carry walks the glass at an odd stride and gives up lit dots as it passes: the forgetting, visiting every dot once a
   lap.
4. A dark dot ahead reads as a wall (θ), so the heading turns toward the open side.

No dot stores "network"; the lanes are the configuration of laying against forgetting under the wall rule. There is no
teacher and no target. `lace/lace.py` is a line-for-line port, checked against the sketch itself compiled on the desk:
the two are identical byte for byte after 777 and 3,000 latches (glass, counters, cursor, every heading).

```
C1 wall coherence above no-wall on 20 of 20 seeds: holds
C1 mean coherence with the wall 1.121 (lowest 1.079); without 1.010 (highest 1.017)
C2 glass all dark after a pause of 342 latches on 20 of 20 seeds: holds
L4 t 0: median overlap above chance 0.519 (range 0.490 to 0.540)
L4 t 85: median overlap above chance 0.168 (range 0.138 to 0.201)
L4 t 170: median overlap above chance 0.064 (range 0.044 to 0.097)
L4 t 342: median overlap above chance 0.138 (range 0.111 to 0.149)
C5 pause 85, resume 85: overlap above the wiped baseline on 20 of 20: holds
L5 median overlap: seeded 0.547; wiped 0.406
```

- **θ does work.** Without the wall, lit dots scatter like noise (coherence 1.01). With it, they keep company (1.12):
  the lanes are made by the refusal.
- **Recall or prune, exactly.** With the headings paused, one lap of the carry leaves the glass entirely dark, whatever it
  held. A dot survives only if something re-lays it within the lap. James's description of his own memory ("if I don't
  call it back within a time frame, it's pruned") is LACE's fourth rule.
- **The memory horizon is about a lap.** Overlap with an earlier glass falls to near chance by half a lap. A first
  version of this test read nothing, because its regrowth window lay beyond the horizon.
- **Seeds regrow structure, inside the horizon.** After a quarter-lap pause, what survived steers the regrowth: overlap
  with the old network 0.547, against 0.406 from a glass wiped dark.
- **What persists longest is the shape of the forgetting.** The overlap falls, then rises again at every whole lap.
  Whether a dot is lit depends on how long since the carry last passed, and after a lap the carry is back at the same
  phase. Sealed and tested over three laps:

```
L9c t 342 (1.0 laps): median overlap above chance 0.138
L9c t 513 (1.5 laps): median overlap above chance -0.002
L9c t 684 (2.0 laps): median overlap above chance 0.108
L9c t 855 (2.5 laps): median overlap above chance -0.015
L9c t 1026 (3.0 laps): median overlap above chance 0.101
```

  At half laps the overlap is at chance: the old network's content is gone. At whole laps about 0.10 remains, and it is
  the carry's own phase. A coincidence appears where the carry's cut meets itself, and what the glass keeps longest is
  not what it learned but the rhythm of its own pruning.

So LACE learns, in a sense with different constraints from stages 1–8: no target, a shared memory with no owner, a fixed
forgetting window, and refusal as the shaping force. What it keeps is where headings have been able to keep going.

### Stage 10: the field child

James: bias is better described as a pressure field than as discrete vectors snapping at convergence; "coincidence
happens after a cut because you have to frame it". The nursery child answers by argmax. The field child answers by
balance: every active commitment presses toward each answer it holds with conductance history / load, and the reading
is where the pressures balance, Σ g·a / Σ g, a resistor network's settled potential, kept exact. It becomes a whole
number only at the mouth (nearest, half to even), and "right" means the mouth lands on the truth.

```
F1 diag 2280 cases: field failed to move toward A in 0 steps; argmax changed verdict more than through one tie in 0 cases; the mouth stepped more than once in 2228 cases; the right/wrong verdict at the mouth flipped more than once in 0 cases
F2 D 3 field PLAIN: unwound after ['never'] on seeds 1-20 (median 99)
F3 D 1 field SELF: unwound after [2] on seeds 1-20 (median 2)
F3 D 3 field SELF: unwound after [4] on seeds 1-20 (median 4)
F3 D 9 field SELF: unwound after [10] on seeds 1-20 (median 10)
```

- **The steps live in the cut, and the cut's alphabet decides how many.** As one commitment's pressure grows, the field
  moves at every step and never jumps. Read as right/wrong, it flips once; read by argmax, once through a tie; read as a
  whole number, it steps through every number between the two answers. The sealed version of this line was wrong (it
  said the whole-number reading steps once); the enumeration above was read after it failed, and is labelled so.
- **In a field, diffuse pressure doesn't cancel.** Scrambles spread position's history over many answers. Argmax ignores
  a spread vote, but a field is pulled by all of it, and position's total pressure grows twice as fast as the pair's. The
  field child without a self-row never unwinds, at any drill length, on any seed.
- **In a field, the self-row is necessary, not optional.** With commitments silenced once their checked record goes
  negative, the field child unwinds after exactly D + 1 rounds on every seed, as predicted. In argmax a self-row made
  unwinding faster; in a field it is the only thing that makes it happen.

### In Lean: what grow can prove (FORCED)

`lean/Grow.lean` uses Lean 4.36's core alone: no Mathlib, no `simp`, no `omega`. Every theorem depends on no axiom, and
the gate (`tools/lean_gate.py`) catches a planted `sorry`.

| Theorem | What it proves |
|---|---|
| `books_shut` | Under any sequence of moves and vents, a conductance's books stay shut: moved = loaded + vented. |
| `insulated_blind`, `insulated_world_blind` | A record that keeps only the probes agreeing with its commitment shows zero disagreement in every world, so it reads the same in any two worlds. |
| `honest_sees` | The honest record of the same probes tells the world [c] from the world [c + 1]. |
| `both_outcomes_confirm` | A verdict that comes out "confirmed" on every piece of evidence is not checkable: no evidence makes it false. |
| `insulated_not_checkable`, `honest_checkable` | "My record shows no disagreement" can't be falsified when read from the insulated record, and can be when read from the honest one. |
| `gap_constant` | In a linear world, the threat gap between running and chasing is the same in every situation (stage 6's exact coincidence). |
| `positional_perfect_on_sheet`, `positional_wrong_on_scramble`, `computing_right` | An answer remembered by position is perfect on its own sheet and wrong once the sheet is scrambled; computing the product is right on every ordering. Satisfying the sheet isn't doing the operation. |
| `hold_no_move` | A step aimed at the learner's own record doesn't move when the batch is already that good. |

```
lean lean/Grow.lean       # 12 lines: "does not depend on any axioms"
```

### The same mechanics, in the build itself

The builder fails the way the learner does, and the same checks catch it.

| What happened | The learner's version | What caught it |
|---|---|---|
| Three instruments read nothing at first: valves with no outlet, a random teacher inside the shallow family, a median the coupled network couldn't hold | a learner whose signal is still | an instrument check sealed before each read |
| A diagnostic printed its conclusion before the number, and the number contradicted it | the 0-anchor: a target assumed, not read | reading the output against the line |
| A scorer matched "CAL stable" inside "VENT-LOCAL stable" and reported one learner's numbers as another's | a reading taken at the wrong cut | two learners agreeing to four decimals: implausible on two cuts |
| The central stage-5 prediction failed (K2) | a commitment meeting contradicting evidence | asking why it fired, instead of tuning until it held |
| Two learners shared an exact total, and it was real: in a linear world the action's effect is one constant | agreement that looks like a bug and isn't | tracing the 24 situations where they differed |
| An instrument check passed on one strong-trap seed while the trap broke on most seeds | a conclusion drawn from one cut | the sealed spread over 20 seeds |
| Twice in stage 7, the teacher's predicted unwinding times missed by the same shape: arithmetic that ignored local coincidences | a model of the world without the world's coincidences | the sealed medians; the habit changed, not the model |

### Stage 11: the witness game, rebuilt from a peer's description (EMPIRICAL, sealed)

A peer agent working with James built a witness game: a hidden pair of procedures over Q, probes that cost, a witness
when the outputs differ, or a declaration that none exists, priced +50 if right and −150 if wrong. It reported that a
learner adjusting its stopping threshold by outcome frequency drifts below the value-optimal threshold, a pull toward
closure. Its code was not reachable here, so `witness/` rebuilds the game from the description, with every open choice
stated, and seals five lines first (`witness/KILL_LINES.md`, commit 00adb0c). T* and the learner's resting point are
computed exactly from the deck; only the learner is simulated.

| p (pairs agreeing everywhere) | probe cost | T* | learner, rounds 301–600 | where wrong : right = 1 : 3 |
|---|---|---|---|---|
| 1/2 | 5 | 8 | 4.50 | 4 |
| 1/2 | 20 | 0 | 4.50 | 4 |
| 3/10 | 5 | 8 | 6.21 | 6 |
| 3/10 | 20 | 1 | 6.21 | 6 |

All five lines held. The learner rests within 0.5 of the threshold where wrong and right declarations stand 1 : 3,
on every point of the grid. That ratio is a count of outcomes; the value optimum also depends on what a probe costs, and
the learner has no input for it (W4 holds by the rule's definition: with the same seeds it moves 0.00). At probe cost 5
it rests below T*, as the peer found; at cost 20 it rests above T* = 0, too cautious. The drift is a frequency rule
read against a value optimum, and its sign follows the cost. Testing by hand (0 to 9) scored higher here than the fixed
schedule (102.3 against 94.1) while never splitting two of the five families: where this build's deck puts its
witnesses decides that comparison, which is why it was reported and not gated.

## Next

- **Isolate as a part.** A buffer place that reads a potential and draws nothing back, so stages compose. The first
  move of the calculus, built into the network.
- **Venting.** Loaded history given back to a shared budget under constraint (forgetting as narrative reduction), so
  shares don't freeze and growth doesn't cascade.
- **Whole numbers on a chip.** The two-cut step needs one solve per input, which suits an ESP32 with the grain as its
  alphabet.

## Tiers and prior art

- **Tiers.** T1, V1, V2 and the birth check are FORCED: exact, every case decided. T4, T5, T6, G1 and G2 are
  EMPIRICAL, on sealed seeds. The mapping of the useful pattern onto stall, split and birth is STIPULATED.
- **Prior art.**
  - Equilibrium propagation: Scellier and Bengio, 2017.
  - Coupled learning in physical networks: Stern, Hexner, Rocks and Liu, 2021. Its updates approach the gradient as its
    physical nudge shrinks; the two-cut rule reaches the gradient's numbers with the nudge as a reading, β = (0; 1). The
    outputs agree; coupled learning takes a material's free and clamped equilibria as primitive.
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
| `grow4.py` | stage 4: valves both ways, the step share, local growth, the median teacher |
| `unwind.py`, `kills5.py`, `kills5b.py` | stage 5: the switched stream, the five learners, the kill lines |
| `rooster.py` | stage 6: actions that produce data, the wound frame, GREEDY, RIGOR, HAND |
| `nursery.py` | stage 7: the child as a bias vector matrix (PLAIN, VENT, SELF), the drill and the scramble |
| `seeds.py` | stage 8: what crosses the night (KEEP, SEED, BLANK) |
| `field.py` | stage 10: the field child (readings where pressures balance, cut only by the mouth) |
| `witness/` | the witness game rebuilt from a peer's description: deck, exact T* and T_eq, the frequency learner, kill lines |
| `lace/` | stage 9: James's LACE sketch, its port, the desk harness and stub, the tests; `tools/lace_check.py` compiles the C and compares |
| `lean/Grow.lean`, `tools/lean_gate.py` | the proofs, and the gate that requires every theorem to depend on no axiom |
| `check.py` | the gate |
| `summarize.py` | the aggregate lines, computed from the outputs |
| `KILL_LINES.md`, `ledger/` | every kill line and amendment, sealed before its read |
| `out_*.txt` | the outputs quoted here |

## Authorship

The model is James Pugmire's: Propagation Logic (V, G, θ and the operator P/G→Q), the rate calculus with no
independent variable, de-reification, the error mechanics, relational mechanics and the useful pattern, and the
pedagogy. He built the logic and the calculus first, as an independent researcher. This build was made by James
with Claude (Anthropic) as a research peer. James set its question (find where a human put the cart before the horse
and called it fundamental, or added a step from an ought instead of a how), the pattern it uses, the mechanics of
winding and unwinding, and the correction of "starting state" to a starting position of accumulated history processed
under constraint. Claude built it and ran it. The same checks caught errors on both sides. Full statement: [AUTHORSHIP.md](https://github.com/ApplePiesFromScratch/framework/blob/main/AUTHORSHIP.md).

MIT (see LICENSE).
