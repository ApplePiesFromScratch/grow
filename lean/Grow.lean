/-
  Grow.lean: what the grow repository can prove about its own mechanics.
  Lean 4.36 core only: no Mathlib, no simp, no omega. Every theorem below is checked with #print axioms, and must
  depend on none (not propext, not Quot.sound, not Classical.choice). Run: lean Grow.lean
-/
namespace Grow

/-! ## Counting lemmas, proved here from how + is built (core's versions can carry propext) -/

theorem zero_add' : ∀ n : Nat, 0 + n = n
  | 0 => rfl
  | n + 1 => congrArg Nat.succ (zero_add' n)

theorem succ_add' : ∀ m n : Nat, (m + 1) + n = (m + n) + 1
  | _, 0 => rfl
  | m, n + 1 => congrArg Nat.succ (succ_add' m n)

theorem add_comm' : ∀ m n : Nat, m + n = n + m
  | m, 0 => (zero_add' m).symm
  | m, n + 1 => (congrArg Nat.succ (add_comm' m n)).trans (succ_add' n m).symm

theorem add_assoc' : ∀ a b c : Nat, a + b + c = a + (b + c)
  | _, _, 0 => rfl
  | a, b, c + 1 => congrArg Nat.succ (add_assoc' a b c)

theorem add_right_comm' (a b c : Nat) : a + b + c = a + c + b :=
  (add_assoc' a b c).trans ((congrArg (a + ·) (add_comm' b c)).trans (add_assoc' a c b).symm)

theorem zero_mul' : ∀ n : Nat, 0 * n = 0
  | 0 => rfl
  | n + 1 => zero_mul' n

/-! ## L1. The books: moved = loaded + vented, under any moves and vents -/

/-- Take up to `x` from `l`: returns (what is left, what was taken); never takes more than is there. -/
def take : Nat → Nat → Nat × Nat
  | 0, l => (l, 0)
  | _ + 1, 0 => (0, 0)
  | x + 1, l + 1 => ((take x l).1, (take x l).2 + 1)

theorem take_sum : ∀ x l : Nat, (take x l).1 + (take x l).2 = l
  | 0, _ => rfl
  | _ + 1, 0 => rfl
  | x + 1, l + 1 => congrArg Nat.succ (take_sum x l)

structure Book where
  moved : Nat
  loaded : Nat
  vented : Nat

inductive Ev where
  | move (d : Nat)
  | vent (v : Nat)

def Book.step : Book → Ev → Book
  | ⟨m, l, v⟩, .move d => ⟨m + d, l + d, v⟩
  | ⟨m, l, v⟩, .vent x => ⟨m, (take x l).1, v + (take x l).2⟩

def Book.shut (b : Book) : Prop := b.moved = b.loaded + b.vented

theorem step_shut : ∀ (b : Book) (e : Ev), b.shut → (b.step e).shut
  | ⟨m, l, v⟩, .move d, h =>
      show m + d = l + d + v from
        (congrArg (· + d) h).trans (add_right_comm' l v d)
  | ⟨m, l, v⟩, .vent x, h =>
      show m = (take x l).1 + (v + (take x l).2) from
        h.trans <| (congrArg (· + v) (take_sum x l).symm).trans <|
          (add_assoc' _ _ _).trans (congrArg ((take x l).1 + ·) (add_comm' _ _))

def runBook : Book → List Ev → Book
  | b, [] => b
  | b, e :: es => runBook (b.step e) es

theorem run_shut : ∀ (es : List Ev) (b : Book), b.shut → (runBook b es).shut
  | [], _, h => h
  | e :: es, b, h => run_shut es (b.step e) (step_shut b e h)

/-- L1: from an empty book, any sequence of moves and vents keeps the books shut. -/
theorem books_shut (es : List Ev) : (runBook ⟨0, 0, 0⟩ es).shut := run_shut es _ rfl

/-! ## L2. Self-insulation: a record that keeps only agreeing probes can't tell worlds apart -/

/-- 0 when the probe agrees with the commitment, 1 when it doesn't. -/
def ind : Bool → Nat
  | true => 0
  | false => 1

/-- How many probes in a record disagree with the commitment `c`. -/
def disagree (c : Nat) : List Nat → Nat
  | [] => 0
  | o :: os => ind (Nat.beq o c) + disagree c os

def keep (o : Nat) (r : List Nat) : Bool → List Nat
  | true => o :: r
  | false => r

/-- The insulated record: a probe is kept only if it agrees with the commitment. -/
def insulated (c : Nat) : List Nat → List Nat
  | [] => []
  | o :: os => keep o (insulated c os) (Nat.beq o c)

theorem keep_blind (c o : Nat) (r : List Nat) (hr : disagree c r = 0) :
    ∀ b, Nat.beq o c = b → disagree c (keep o r b) = 0
  | true, h => (congrArg (fun b => ind b + disagree c r) h).trans ((zero_add' _).trans hr)
  | false, _ => hr

/-- L2a: in every world, the insulated record shows no disagreement at all. -/
theorem insulated_blind (c : Nat) : ∀ w : List Nat, disagree c (insulated c w) = 0
  | [] => rfl
  | o :: os => keep_blind c o (insulated c os) (insulated_blind c os) (Nat.beq o c) rfl

/-- L2b: so it reads the same in any two worlds. -/
theorem insulated_world_blind (c : Nat) (w₁ w₂ : List Nat) :
    disagree c (insulated c w₁) = disagree c (insulated c w₂) :=
  (insulated_blind c w₁).trans (insulated_blind c w₂).symm

theorem beq_refl' : ∀ n : Nat, Nat.beq n n = true
  | 0 => rfl
  | n + 1 => beq_refl' n

theorem beq_succ_ne : ∀ n : Nat, Nat.beq (n + 1) n = false
  | 0 => rfl
  | n + 1 => beq_succ_ne n

/-- L2c: the honest record of the same probes tells the world [c] from the world [c+1]. -/
theorem honest_sees (c : Nat) : disagree c [c] ≠ disagree c [c + 1] := fun h =>
  have h0 : disagree c [c] = 0 := congrArg (fun b => ind b + 0) (beq_refl' c)
  have h1 : disagree c [c + 1] = 1 := congrArg (fun b => ind b + 0) (beq_succ_ne c)
  Nat.noConfusion (h0.symm.trans (h.trans h1))

/-! ## L3. Both outcomes confirm: a verdict that can't come out false is not checkable -/

def checkable {E : Type} (V : E → Bool) : Prop := ∃ e, V e = false

theorem both_outcomes_confirm {E : Type} (V : E → Bool) (h : ∀ e, V e = true) : ¬ checkable V :=
  fun ⟨e, he⟩ => Bool.noConfusion ((h e).symm.trans he)

/-- L3a: "my record shows no disagreement", read from the insulated record, is not checkable. -/
theorem insulated_not_checkable (c : Nat) :
    ¬ checkable (fun w : List Nat => Nat.beq (disagree c (insulated c w)) 0) :=
  both_outcomes_confirm _ (fun w => congrArg (fun n => Nat.beq n 0) (insulated_blind c w))

/-- L3b: the same verdict read from the honest record is checkable. -/
theorem honest_checkable (c : Nat) : checkable (fun w : List Nat => Nat.beq (disagree c w) 0) :=
  ⟨[c + 1], congrArg (fun n => Nat.beq n 0) (congrArg (fun b => ind b + 0) (beq_succ_ne c))⟩

/-! ## L4. The rooster: in a linear world, the gap between running and chasing is one constant -/

/-- A linear threat: weights w0 w1 on the situation (x0, x1), wr wc on the action inputs (run, chase). -/
def threat (w0 w1 wr wc x0 x1 r ch : Nat) : Nat := w0 * x0 + w1 * x1 + r * wr + ch * wc

/-- L4: threat(run) + 10·wc = threat(chase) + 10·wr in every situation (x0, x1): the gap doesn't depend on x. -/
theorem gap_constant (w0 w1 wr wc x0 x1 : Nat) :
    threat w0 w1 wr wc x0 x1 10 0 + 10 * wc = threat w0 w1 wr wc x0 x1 0 10 + 10 * wr :=
  let A := w0 * x0 + w1 * x1
  show A + 10 * wr + 0 * wc + 10 * wc = A + 0 * wr + 10 * wc + 10 * wr from
    (congrArg (fun z => A + 10 * wr + z + 10 * wc) (zero_mul' wc)).trans <|
      (add_right_comm' A (10 * wr) (10 * wc)).trans <|
        congrArg (fun z => A + z + 10 * wc + 10 * wr) (zero_mul' wr).symm

/-! ## L5. The times tables: an answer remembered by position satisfies the sheet, not the operation -/

def answers (s : List (Nat × Nat)) : List Nat := s.map (fun q => q.1 * q.2)

/-- Remembering answers by position: the questions themselves are never read. -/
def positional (memory : List Nat) (_ : List (Nat × Nat)) : List Nat := memory

/-- Computing: each question is read and its product formed. -/
def computing (s : List (Nat × Nat)) : List Nat := answers s

/-- L5a: on the sheet it was formed from, positional memory is perfect. -/
theorem positional_perfect_on_sheet (s : List (Nat × Nat)) : positional (answers s) s = answers s := rfl

/-- L5b: scramble a two-question sheet whose products differ, and positional memory is wrong. -/
theorem positional_wrong_on_scramble (a b : Nat × Nat) (hne : a.1 * a.2 ≠ b.1 * b.2) :
    positional (answers [a, b]) [b, a] ≠ answers [b, a] := fun h =>
  hne (List.cons.inj (h : [a.1 * a.2, b.1 * b.2] = [b.1 * b.2, a.1 * a.2])).1

/-- L5c: computing is right on every ordering of any sheet. -/
theorem computing_right (s : List (Nat × Nat)) : computing s = answers s := rfl

/-- The sheet from the memory: 3 x 4 and 2 x 5, then scrambled. -/
example : positional (answers [(3, 4), (2, 5)]) [(2, 5), (3, 4)] ≠ answers [(2, 5), (3, 4)] :=
  positional_wrong_on_scramble (3, 4) (2, 5)
    (fun h => Bool.noConfusion (congrArg (Nat.beq (3 * 4)) h : true = false))

/-! ## L6. The hold: a step aimed at the learner's own record doesn't move when the batch is already that good -/

def calStep (g loss target : Nat) (move : Nat → Nat) : Nat :=
  match Nat.ble loss target with
  | true => g
  | false => move g

theorem hold_no_move (g loss target : Nat) (move : Nat → Nat) (h : Nat.ble loss target = true) :
    calStep g loss target move = g :=
  congrArg (fun b => match b with | true => g | false => move g) h

end Grow

#print axioms Grow.books_shut
#print axioms Grow.insulated_blind
#print axioms Grow.insulated_world_blind
#print axioms Grow.honest_sees
#print axioms Grow.both_outcomes_confirm
#print axioms Grow.insulated_not_checkable
#print axioms Grow.honest_checkable
#print axioms Grow.gap_constant
#print axioms Grow.positional_perfect_on_sheet
#print axioms Grow.positional_wrong_on_scramble
#print axioms Grow.computing_right
#print axioms Grow.hold_no_move
