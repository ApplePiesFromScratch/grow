# Kill lines, written before any run

The network: places (nodes) joined by conductances. Inputs and two bias places are clamped at potentials; the free
places settle where the books close (Kirchhoff: at every free place, what flows in equals what flows out). The output
is the reading at one free place. The task: match a teacher network of the same shape on inputs it was not trained on.

**T1 (expected FORCED).** Carry the nudge as a reading anchored at 0, β = (0; 1): the output is pulled toward its
target through a conductance β. Solve once, over readings. Each edge's learning signal is half the rate slot of its own
drop mixed with itself, Δv·Δv. Kill: on 200 random networks, any edge whose signal differs, by any amount, from the
textbook gradient of ½(output − target)² against that conductance (computed separately, by the adjoint system, in
plain fractions).

**T1p.** Drop one strip of mix ((a;b)(c;d) = (ac; ad) instead of (ac; ad + bc)). Kill if T1 still holds.

**T2.** A free place with no conductance to anything: the solve must refuse with a named θ at its pivot. Kill if any
number comes out.

**T3.** The step is an anchored ratio read from the error itself: move along the signal until the linear reading of
the error says zero, α = L / Σ g². It refuses (θ) when the signal is still. Kill if it divides by a still signal, or if
the books of conductance (start + moves = now, in whole grains) open.

**T4 (EMPIRICAL, sealed read).** Teacher and student share a shape (9 places, 26 conductances); 12 training inputs, 40
held-out. The student starts with every conductance equal (no random start). Conductances are whole numbers of grains
(1/1024), rounded after each step. 40 steps each.
- TWO-CUT: the T1 signal, the T3 step. No constant is tuned.
- CONTROL: the same signal computed the textbook way, in floats, with a fixed learning rate chosen from a grid on
  seed 1 (the best held-out error there).
Both refuse to take a conductance below 0 (it stops at the wall, counted). Seed 1 shapes; seed 2 is read once.
Kill: on seed 2, TWO-CUT's held-out error after 40 steps is larger than CONTROL's.

**T5 (EMPIRICAL).** The same on seed 2 with a random student start. Reported, no kill line: it reads what the equal
start costs or buys.

## Additions before the sealed read (seed 1 only)

1. The control's best rate on seed 1 was the largest in the grid (1/4), so the grid did not find the control's best.
   The grid now runs from 16 down to 1/8192 (powers of 2), and a rate that leaves the bounds or floats a place counts
   as failed.
2. T1 says the two learners' signals are the same number. So T4 does not compare two-cut against backprop as signals.
   It compares a step read from the error (the anchored ratio) against a fixed rate chosen on seed 1. The README must
   say so.

## After the sealed read

**T6 (EMPIRICAL, written before running).** Seeds 3 to 22, equal start, the control's rate as chosen on seed 1 (8),
and also the control's best rate per seed chosen on that seed's own held-out set (a control given an advantage
TWO-CUT doesn't get). Kill: TWO-CUT's held-out error is larger than the seed-1-tuned control's on more than 5 of the 20
seeds.

## Stage 2: valves and growth (written before any of this code ran)

A valve is an edge that conducts from p to q only when v_p ≥ v_q, and is a wall otherwise (the physical form of a
ReLU). The settled state is where the books close with every valve consistent: an open valve has a drop ≥ 0, a shut
valve a drop ≤ 0. Settling flips inconsistent valves and solves again; if it doesn't come to rest in 60 solves, THETA
("no settled state"), named.

**V1 (expected FORCED).** With the valves held as the free cut settles them, the two-cut signal equals the adjoint
gradient (valves held) on every edge, on 200 random valve networks. A valve sitting exactly at a drop of 0 is counted
and reported. Kill: any difference. Plant: drop a strip of mix.

**V2.** Every settled state is consistent (no open valve with a negative drop, no shut valve with a positive drop) and
the books close at every free place. Plant: settle with one valve forced open against its drop.

**G1 (EMPIRICAL, sealed read on seeds 2-21).** Teacher: 2 inputs, 2 bias places, 4 hidden places, every edge a valve
in the direction of increasing index (p < q conducts p → q), conductances 1..16. Student GROW starts with 0 hidden
places. Each step is a two-cut step (anchored ratio). The stability boundary: when two steps in a row each lower the
training error by less than 1/16 of itself, the student adds one hidden place, born with 1 grain on each of its edges,
up to 6 places. Student FIXED-4 has the teacher's shape from the start (equal conductances). 80 steps each. Held-out
error on 40 inputs.
Kill: GROW's held-out error is larger than FIXED-4's on more than 10 of the 20 seeds.

**Amendment 3, before any learning run.** The sealed valve design has no outlet: valves conduct only toward later
places, and the output has none, so at rest no current flows and every open valve sits at a drop of exactly 0 (3155
of 3155 open valves on 200 networks; the V1 plant changed nothing). Fix: the edges from b0 (potential 0) to each free
place are plain two-way conductances (the outlet, always open). Every other edge stays a valve. V1, V2 and G1
otherwise unchanged. Added guard: V1 must also report that most open valves carry a drop that is not 0.

## Stage 3: born from the conflict, carrying history (written before this code ran)

G1 found newborn places inert: born identical, with no history, they settle at one potential and get one signal.

**G2.** On a stall, find the conflict: the valve whose per-input signals disagree most, measured as
(sum of its positive signals) × (sum of its negative signals' sizes), largest wins (ties: first in order). Split it:
p → q with conductance g becomes p → h → q with 2g on each half (in series, the same conductance g), so at birth the
network computes the same function on every input (checked: kill if any training or held-out output changes at a
split). h also gets edges to every other earlier place and to o, born at 0 (walls) except the split halves.
A place may be born only from a valve with conflict > 0; with none, no growth (the stall is recorded).
Same task, seeds, steps, stall rule and FIXED-4 as G1.
Kill: GROW2's held-out error is larger than FIXED-4's on more than 10 of the 20 seeds (2-21).
Also reported, no kill line: GROW2 against G1's GROW, and against NONE.

Prior art: function-preserving growth (Net2Net, Chen, Goodfellow and Shlens, 2016); growing networks where the error
stalls (cascade-correlation, Fahlman and Lebiere, 1990).

**Amendment 4, before G2's code ran.** As sealed, a split valve that is shut on an input leaves h with no open path
(p → h and h → q both shut), so h floats and the solve refuses (θ): the function would not be kept at birth on exactly
the inputs that make the valve conflicted. Fix: the second half is born as two opposing valves, h → q and q → h, each
2g (together a two-way conductance 2g), so h always settles at q's potential when p → h is shut and no current flows,
as before the split. Learning may later make either direction a wall. New places are placed in the order just before
q (between the hidden places around it). The kill line is unchanged.

## Stage 4: no learning constant (written before this code ran)

What stages 1–3 left as constants: the stall share (1/16), the global stall test, the cap on places. And one
structural ought: every valve conducts only toward later places, so nothing pulls a place down except the 0 bias.
Every network in that family is max-like, and depth can't add to it.

**B1, valves both ways.** Each pair (p, q) with q free gets two valves, p → q and q → p, each with its own
conductance (b0's edges stay two-way). Teacher: 2 inputs, 4 hidden places, both-way valves, conductances 0..16 (0 is a
wall). Instrument check, on seed 1 before any comparison: NONE (0 hidden, both-way valves) and FIXED-4 (teacher's
shape), 80 anchored steps each; the ratio of held-out errors is reported. The sealed read means something only if
FIXED-4 beats NONE on seed 1; if not, that is recorded and the teacher redesigned before any sealed read.

**M, the step share.** For each conductance at each step:
- c = |α g| is the move the context asks for now (α the anchored ratio along the full signal);
- L is its loaded history: the total distance it has moved so far;
- D = α (Σ_k |s_k| − |Σ_k s_k|) is drag: per-input demands that cancel.
It moves by the share c/(c + L + D) of its full move, and the step along that shaped direction is anchored again,
α' = Loss / Σ g·(share·g), refusing (θ) when still. No constant.

**M, growth.** After each step, at the conductance with the most drag: if D > c + L (drag exceeds what the context
and the history support), split it as in G2 (function kept at birth). The halves inherit its L. At most one birth per
step. A resource bound of 8 hidden places (compute, not a learning constant).

**B2 (EMPIRICAL, sealed read, seeds 2–21, both-way teacher).** Learners, 80 steps each, held-out error on 40 inputs:
- LEARNER-M: shares and local growth, starting from 0 hidden;
- GROW2: the anchored step and G2's global stall rule, starting from 0 hidden;
- FIXED-4: the anchored step, the teacher's shape, every conductance 8.
Kill (a): LEARNER-M worse than GROW2 on more than 10 of 20. Kill (b): LEARNER-M worse than FIXED-4 on more than 10 of
20. Also reported: how many conductance-steps moved 0 grains (the grain floor: a share too small to move anything).

**Redesign 1 of the B teacher, after the failed instrument check, before any sealed read.** Trained 300 steps on
seed 1, NONE reaches train error 1.6e-4 against a target spread of 0.61: random both-way teachers lie almost inside
the shallow family (a passive network keeps each place between the potentials around it, so outputs are smooth
monotone blends of their sources). New teacher: the rule target = median(x0, x1, m), with m drawn per seed from 2..8.
Its plateau (output m whenever m lies between x0 and x1) can't be held exactly by any network with no hidden place:
that would need both inputs walled off on both sides, which makes the output constant everywhere. Instrument check
again on seed 1 (NONE against FIXED-4, 80 steps). If FIXED-4 still does not beat NONE, that is recorded, and stage 4
reports the structural finding instead of a sealed read.

**Fix found in seed-1 shaping (no sealed read affected).** LEARNER-M split a conductance at 0 grains (a wall): drag
is read on walls too, since an open valve with no conductance still has a drop. A place born from a wall has nothing
to settle against, so every input floated and every later step refused (seed 1, from step 19). A place may now be born
only from a live conductance (more than 0 grains); a wall carries no history to inherit.

## Stage 5: winding, insulation and unwinding (written before this code ran)

Stage 4's share c/(c + L + D) moves a conductance less the more loaded it is (L) and the more its demands conflict
(D). That is insulation: a committed learner resists change, and contradiction makes it move less. Stage 5 tests
insulation and two ways of releasing it.

**The stream.** The stage-1 network (3 inputs, 3 hidden places, 26 conductances, linear). 80 steps. Teacher A for
steps 1–30, teacher B (other conductances, same shape) for steps 31–80. Each step brings a fresh batch of 12 inputs,
whose targets are the teacher's output plus noise of −1, 0 or +1 (whole, exact). The learner first predicts the batch
(its prequential error, ½(output − target)² averaged: its own conclusion checked against data it has not trained on),
then trains one step on it. Every learner starts with every conductance at 8, in grains of 1/1024, walls at 0.

**Learners.**
- FLAT: the anchored step along the full signal; no history.
- LOADED: stage 4's share c/(c + L + D), anchored again.
- VENT-DIFFUSE: LOADED, plus: when the prequential error rises on two batches in a row (two cuts), every conductance
  gives back the same amount of loaded history, the mean over conductances of min(L, c).
- VENT-LOCAL: LOADED, plus a signed history H (the sum of its signed moves). A conductance whose current demand opposes
  the direction of its history on two batches in a row (two cuts: one could be noise) gives back min(L, c) of its loaded
  history, and |H| shrinks by the same amount. Only the contradicted commitments are released.
The books: the total distance moved = L now + everything vented, for every conductance.

**Instrument check, seed 1, before any sealed read.** The switch must show: FLAT's prequential error at step 31 is
above its mean over steps 11–30. The noise must show: FLAT's mean over steps 11–30 is above ⅓ (the noise floor:
½ × the mean of n² = ½ × ⅔). Both are reported; if either fails, the stream is redesigned before any sealed read.

**Sealed read, seeds 2–21.** Stable error: mean prequential error over steps 11–30. Switch error: over steps 31–50.
- K1, insulation buys noise resistance. Kill if LOADED's stable error is worse than FLAT's on more than 10 of 20.
- K2, insulation costs adaptation. Kill if LOADED's switch error is better than FLAT's on more than 10 of 20.
- K3, local unwinding releases it. Kill if VENT-LOCAL's switch error is not below LOADED's on more than 10 of 20.
- K4, local beats diffuse. Kill if VENT-LOCAL's switch error is worse than VENT-DIFFUSE's on more than 10 of 20.
- K5, unwinding keeps the stability. Kill if VENT-LOCAL's stable error is worse than FLAT's on more than 10 of 20.

## Stage 5b: anchor on the learner's own record (written after the stage-5 read, before this code ran)

The stage-5 read: K2 fired, so insulation did not cost adaptation. Asked why: the anchored step aims every batch at 0
error, which noise puts out of reach (after its step a batch sits at 0.43, above the floor of ⅓, with each
conductance moving about 1.9 per step against a start of 8). The step itself assumed a reachable 0: an ought.

**CAL.** The anchored step along the full signal, aimed at the learner's own record instead of 0:
α = (Loss − 12 · P*) / Σ g², where P* is the smallest prequential error it has had on any earlier batch (its best
checked prediction; on the first batch there is none, and it aims at 0). When Loss ≤ 12 · P* the batch is already as
good as its best: no step (counted). No history shares, no constant.

**Sealed read, fresh seeds 22–41** (seeds 2–21 are spent), same stream as stage 5:
- K6. Kill if CAL's stable error is worse than FLAT's on more than 10 of 20.
- K7. Kill if CAL's stable error is worse than LOADED's on more than 10 of 20.
- K8. Kill if CAL's switch error is worse than LOADED's on more than 10 of 20.
Seed 1 is run first, as shaping, and reported.

## Stage 6: the rooster (written before this code ran)

Every learner so far was passive: its data arrived whatever it did. Here its action produces part of its data.

**The world.** Each situation is two inputs x0, x1 (0..10) and an action, encoded one-hot as two more inputs: run =
(10, 0), chase = (0, 10). The threat that comes back is a teacher network's output (4 inputs, 3 hidden places,
conductances 1..16) plus noise of −1, 0 or +1. The real teacher has run's conductances to every place scaled ×8 and
chase's ×1: running brings the charge.

**The wound frame.** Before any real step, the learner (the same shape, every conductance 8) takes 20 CAL steps on a
false teacher with the scaling reversed (chase ×8, run ×1), seeing both actions: "chasing brings the charge".

**Each real step.** 12 situations. For each, the learner predicts the threat for both actions and picks one; it sees
only the threat of the action it took. Then one CAL step on the 12 it saw. 60 steps.

**Learners.**
- GREEDY: takes the action it predicts is less threatening.
- RIGOR: takes that action unless it can't tell them apart by its own checked record: if half the squared gap between
  the two predictions is no more than its best prequential error P*, it takes the other one. An action it has never
  checked in the real world is taken once. No constant.
- HAND: GREEDY, but for the first real step every action is chase (the hand held), then alone.

**Measures.** Counterfactual error: on 40 held-out situations, ½ (prediction − noiseless threat)² for both actions,
averaged, after step 60. Lived threat: mean threat over all 720 situations.

**Instrument check, seed 1.** The trap must show: after the wound frame GREEDY predicts chase as more threatening on
most of the 40 held-out situations, and over 60 steps GREEDY chooses chase on fewer than half its situations. If not,
the world is redesigned before any sealed read.

**Sealed read, seeds 42–61.**
- K9. Kill if GREEDY's counterfactual error is not above RIGOR's on more than 10 of 20.
- K10. Kill if RIGOR's lived threat is not below GREEDY's on more than 10 of 20.
- K11. Kill if HAND's counterfactual error is not below GREEDY's on more than 10 of 20.
Prior art: exploration against exploitation (bandits); intervention against observation (Pearl's do); performative
prediction (Perdomo and others, 2020).

## Lean: what grow can prove (written before the file was written)

`lean/Grow.lean`, Lean 4.36 core, no Mathlib, no `simp` or `omega`. Each theorem must print "does not depend on any
axioms" under `#print axioms`. Kill: any theorem below fails to compile, or depends on any axiom.

- **L1, the books.** A conductance's ledger (moved, loaded, vented) under any sequence of moves and vents, where a vent
  takes at most what is loaded, keeps moved = loaded + vented.
- **L2, self-insulation.** A record that keeps only the probes agreeing with its commitment shows zero disagreement in
  every world, so it can't tell any two worlds apart; an honest record of the same probes can.
- **L3, both outcomes confirm.** A verdict that returns "confirmed" on every piece of evidence is not checkable: no
  evidence makes it false.
- **L4, the rooster's gap.** For a linear threat over (x0, x1, run, chase), the gap between running and chasing is the
  same in every situation.
- **L5, the times tables.** On a two-question sheet, an answer remembered by position is right on the sheet as given and
  wrong on its scramble; computing the product is right under every ordering.
- **L6, the hold.** A step aimed at the learner's own record doesn't move when the batch is already that good.

## Stage 7: the nursery, a child built as a bias vector matrix (written before this code ran)

**The child.** A matrix of commitments over the times-tables sheet. For a question (a, b) at position p, two
commitments are active: "position p means answer A" (load 1) and "the pair (a, b) means answer A" (load 2). Each holds
whole-number loaded history per answer (laid when an answer is revealed). With equal support, the lighter commitment
reads louder (the useful pattern: the simplest pattern supported propagates fastest): score = history / load.
- PLAIN: answers with the highest summed score; a tie is θ ("not yet"), never a guess.
- VENT: PLAIN, plus: when a checked answer is wrong, each active commitment whose top answer was that wrong answer gives
  back one unit of its history for it (the books: laid = held + vented).
- SELF: the matrix includes itself. A self-row keeps each commitment's checked record (+1 when its top answer held, −1
  when it snapped). It answers with the active commitment whose record is best (equal records: the lighter one).

**The teacher (me).** A sheet of 12 questions (a, b in 2..12, all products different). Round 1: the fixed layout, the
child answers (it knows nothing: θ), then sees the answers. Rounds 2..D+1: the same layout (the drill). Then 20 rounds,
each a fresh scramble. Every round the child commits its answers before seeing the truth (local correction).
After each scramble round it answers 5 fresh held-out layouts; it has unwound when all 60 are right.

**Predicted from the arithmetic, before running (a check of the build).** After the drill, position's history for its
old answer is D + 1, and the pair's for the truth is (D + 1 + s) / 2 after s scramble rounds.
- PLAIN unwinds when (D + 1 + s) / 2 > D + 1: s = D + 2 (D = 1, 3, 9 → 3, 5, 11).
- VENT unwinds when (D + 1 + s) / 2 > D + 1 − s: s = ⌊(D + 1) / 3⌋ + 1 (D = 1, 3, 9 → 1, 2, 4).
- SELF unwinds after 1 scramble round, at every D.
Kill: at any D, the median over seeds 1–20 differs from the prediction.

**K15 (EMPIRICAL).** The same with one wrong answer per round from the teacher (the answer of another question on the
sheet). Kill if SELF's final held-out accuracy (10 fresh layouts after 20 scramble rounds, D = 3) is below PLAIN's on
more than 10 of 20 seeds. Reported beside it: VENT.

**Stage 7b, after the stage-7 build check fired (written before this code ran).** Every median was slower than the
arithmetic. The proposed cause: a random scramble often returns some question to its home position, and there the
positional commitment is confirmed (SELF's record for it holds; VENT vents only where the child was wrong). Test: the
teacher scrambles with derangements (no question returns to its home position); everything else as stage 7. If the
cause is right, no median exceeds the arithmetic: PLAIN ≤ D + 2, VENT ≤ ⌊(D + 1)/3⌋ + 1, SELF = 1. (A median may fall
below, since a question met earlier at a position adds to the truth's score.) Kill: any median above its bound, or SELF's
median other than 1.

## Stage 8: seeds, not records (written before this code ran)

James: memory as seeds more than anchors: a large method compressed into heuristics, bias vectors that regrow the
structure in a new context. Every child below is a SELF child (stage 7); they differ only in what crosses the night
between two sheets.

**The curriculum.** Sheet 1: 12 questions, D = 3 drill rounds, then 6 derangement scrambles. The night. Sheet 2: 16 new
questions (all 16 products different, none shared with sheet 1), D = 3 drill rounds, then derangement scrambles. On
sheet 2 the child answers 5 fresh held-out layouts after the drill, before any scramble (round 0), and after each
scramble round; it has unwound when all are right.

**What crosses the night.**
- KEEP: everything, every count and every record.
- SEED: only a seed: for each kind of commitment (position, pair), the sign of its kind's summed checked record on
  sheet 1. On sheet 2 each new commitment's record starts at its kind's sign (+1 or −1). Two numbers.
- BLANK: nothing.

**Predicted, with the coincidences counted (derangements during training; held-out layouts random).**
- BLANK forms the shortcut on sheet 2 and unwinds after 1 scramble round (stage 7b).
- KEEP: positions 0–11 carry negative records from sheet 1, so no shortcut there; positions 12–15 are new, with no
  record, so the shortcut forms there and unwinds after 1 round.
- SEED: every position-commitment starts at −1 and every pair-commitment at +1, so the pair is read from the first
  drill round and the shortcut never forms: unwound at round 0.
- Memory carried across the night: SEED 2 numbers; KEEP every count and record.
Kill: on seeds 1–20, the median unwinding round differs from these (SEED 0, KEEP 1, BLANK 1).

## Stage 9: LACE as learning under other constraints (written before this code ran)

LACE (James's sketch, `lace/lace.ino`): 96 headings on a glass of 8,192 dots. Each latch: the forgetting carry clears
dots at an odd stride (every dot once a lap); each heading reads three dots 9 ahead (straight, and 4/64 of a turn each
side), turns away from dark (θ: a wall), steps, and lays a lit dot. No teacher, no target. Here the bar is 4 (24 dots
forgotten a latch), so one lap of the carry is 8192 / 24 = 341⅓ latches.

**C0, the port.** A Python port of the latch. Kill: after 3,000 latches from the C sketch's own start, the port's glass,
counters (laid, forgot), cursor and every heading's place and direction differ from the C sketch compiled on the desk.

**C1, θ does work (the ablation).** Coherence: among lit dots, the share of their 4 neighbours that are lit, divided by
the glass's lit share (1 means scattered like noise; above 1 means lit dots keep company). After 3,600 latches: kill if
the wall rule's coherence is not above the no-wall build's (reads always open) on more than 10 of 20 seeds.

**C2, recall or prune, exact.** Pause the laying (the headings stop) while the carry runs on. Prediction (FORCED by the
odd stride): once the pause covers a full lap (342 latches), the glass is all dark, whatever it held. Kill: any dot lit
after a pause of 342 latches, on any of 20 seeds.

**C3, seeds regrow structure.** After 3,600 latches, take the lit set S. Pause for k latches, resume for 1,200, and take
S'. The baseline: the same headings resume on a glass wiped dark at the pause. Overlap J = |S ∩ S'| / |S ∪ S'|.
- Kill if, at k = 85 (a quarter lap), J is not above the baseline's on more than 10 of 20 seeds.
- Kill if, at k = 342 (a full lap), J differs from the baseline's on any seed (by C2 the states are the same).
Reported, no kill line: J at k = 0, 170, 256.

**Stage 9b, after C3 read nothing (written before this code ran).** Chance overlap for two glasses with lit shares p and
q (placed independently): pq / (p + q − pq). From the glass at 3,600 latches, continue without a pause and read the
overlap J(t) after t latches.
- Instrument check, seed 1 first: J(85) must exceed chance; if not, stop and report.
- C4, the memory horizon. Kill if J(85) − chance is not above J(684) − chance on more than 10 of 20 seeds.
- C5, seeds inside the horizon. Pause k = 85, resume r = 85, against the wiped baseline (same headings, glass dark at
  the pause). Kill if J is not above the baseline's on more than 10 of 20 seeds.
Reported: J(t) − chance at t = 0, 43, 85, 170, 342, 684, by median.

**Stage 9c, testing the carry-phase explanation (written before this code ran).** If the recurrence at one lap is the
forgetting carry's phase, the excess overlap J(t) − chance peaks at whole laps and dips between them. Read t = 171, 342,
513, 684, 855, 1026 (half-lap steps). Kill if J(342) − chance is not above both J(171) and J(513) − chance, or J(684)
not above J(513) and J(855), on more than 10 of 20 seeds (counted per seed: both conditions must hold).

## Stage 10: the field child (written before this code ran)

James: bias is better described as a pressure field than as discrete vectors snapping at convergence, and "coincidence
happens after a cut because you have to frame it". The stage-7 child is discrete: it answers by argmax. The field child
answers by balance: every active commitment presses toward each answer it holds, with conductance history / load, and
the reading is where the pressures balance, the weighted mean Σ g·a / Σ g (a resistor network's settled potential).
The reading is exact (a fraction); it is cut to a whole number only by the mouth (nearest, half to even), and "right"
means the mouth lands on the truth.

**F1, where the step lives (FORCED).** One question: the pair's history for the truth T is fixed at h (2..20), and the
position's history for another answer A (with A − T from −60 to 60, not 0) grows from 0 to 20. Kill if, in any case:
the field reading fails to move strictly toward A at every step; or the argmax reading changes more than once; or the
field reading cut by the mouth changes more than once. (The field moves at every step; the steps exist only at cuts.)

**F2, diffuse pressure in a field (predicted, derangements, D = 1, 3, 9, seeds 1–20).** In argmax, the positional
history spread over many answers by the scrambles cancels out. In a field it still pulls: each scramble round adds one
unit of position history at some answer, so position's total pressure, D + 1 + s, grows twice as fast as the pair's,
(D + 1 + s)/2. Predicted: the field PLAIN child never unwinds within 20 scramble rounds, at any D, on any seed.

**F3, the self-row in a field.** Field SELF: a commitment whose checked record has gone negative is silenced
(conductance 0). Position records fall by one each scramble round (D after the drill), so all are silenced after D + 1
rounds and the reading is the pair's alone. Predicted: field SELF unwinds after exactly D + 1 rounds (2, 4, 10), on
every seed. Kill: any seed off the prediction in F2 or F3.

## Constants audit: the equal start (written before this code ran)

James: "identicality is on the reification nose; potential hidden constant bug". Every equal start in grow sets each
conductance to 8 grains-units, and every teacher draws its conductances from 1..16 (mean 8.5): the equal start sits at
the centre of the teacher's range. If the stage-1 results lean on that, the start carried knowledge of the teacher.
**A1.** Stage 1 (T4/T6 setting, seeds 3–12): the TWO-CUT learner and the seed-1-tuned CONTROL (rate 8), each started
with every conductance at 1, 8 and 64. Kill if TWO-CUT's held-out error is worse than CONTROL's on more than 5 of 10
seeds at start 1 or at start 64 (the stage-1 claim must not depend on starting at the teacher's centre).
**A2.** T5 (equal start beat random): reported for the starts 1, 8 and 64 against the random start, no kill line; if the
equal start wins only at 8, T5 is recorded as resting on the hidden constant.
