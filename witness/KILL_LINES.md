# Witness game, rebuilt from a peer's description: kill lines, sealed before any code was written

A peer agent (Baxter, working with James Pugmire) reported building a witness game and playing it with coded players.
Its code is not reachable from here, so this is an independent rebuild from the description, with every choice the
description leaves open made here and stated. Agreement of any number below with the peer's would be agreement of
outputs on two different builds, nothing more; the lines test claims that should not depend on the build.

**Game.** Each round hides a pair of procedures f, g over Q. A probe x reads f(x) and g(x); if they differ, x is a
witness and the round ends. The player may instead declare that no witness exists (THETA). Budget 100 per round; each
probe costs c (5 unless stated). Witness found at probe n: score 100 − c·n. THETA after n agreeing probes: right,
100 − c·n + 50; wrong, 100 − c·n − 150. After the last probe of the schedule the player must declare.

**Deck.** With share p the pair agrees on every input (I1 x + x / 2x; I2 (x + k)² / x² + 2kx + k²; I3 x/2 + x/2 / x;
I4 (x − k) + k / x; k in 1..3). Otherwise one of five families, equally likely, parameters uniform:
W1 min(x, c) / x, c in {1, 2, 3, 5, 8}; W2 max(x − k, 0) / x − k, k in {1, 2, 3}; W3 x + k wrapped into [0, M) / x + k,
M in {8, 16, 256}, k in {0, 1, 2, 3}; W4 x / x·x; W5 round-half-even(x) / x.

**Schedules.** S (the fixed schedule): 0, 1, 2, −1, 1/2, 3, 10, 300, −7/3, 100/7. H (hand testing): 0, 1, ..., 9.

**Players.** OPT(T): declare after T agreeing probes; T* is the T with the highest exact expected score. FREQ: a real
threshold T from 5, declaring once agreements reach ceil(T); after a right THETA T falls by 0.1, after a wrong one it
rises by 0.3 (the 3:1 price of the payoff), clamped to [0, 10]; witness rounds leave it. 600 rounds, seeds 1..5.
T_eq: the integer n where FREQ's expected drift is up for thresholds in (n − 1, n] and not up in (n, n + 1], computed
exactly from the deck.

| Line | Prediction | Killed if |
|---|---|---|
| W1 | At p = 1/2, c = 5, FREQ's mean threshold over rounds 301–600 (five seeds) is below T* (the peer's finding 1). | it is not below |
| W2 | On the grid p in {1/10, 3/10, 1/2, 7/10}, c in {5, 20}, FREQ's mean sits within 1 of T_eq. The rule settles where wrong and right declarations stand 1 : 3, a ratio of outcome counts. | off by more than 1 anywhere |
| W3 | At p = 1/2, c = 20, FREQ's mean is above T*: a dearer probe moves the value optimum and not the frequency rule, and the drift changes sign. | not above |
| W4 | Between c = 5 and c = 20, FREQ's mean moves by less than 1 at every p, while T* moves by at least 1 at some p. | either fails |
| W5 | Plant: price a wrong THETA at 15 (up-step 0.03) and FREQ's mean at p = 1/2, c = 5 falls to 1 or below. | it does not |

The hand-testing schedule H is reported, not gated: where the deck puts its witnesses is this build's choice, so its
wrong-THETA rate under H measures the deck as much as the schedule.
