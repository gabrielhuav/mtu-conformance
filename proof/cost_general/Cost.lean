import Std

/- Cost of selecting an earlier row. The per-phase prices are inputs to this
   model. All other amounts follow from locating the first qualifying row.
   This file needs only the standard library of Lean 4.12.0. -/
namespace MTU.Cost

def width (b : Nat) : Nat := 2 * b + 6

def total : List Nat → Nat
  | [] => 0
  | x :: xs => x + total xs

-- One entry p per discarded row. There is no uniformity assumption.
def discarded (b : Nat) (ps : List Nat) : Nat :=
  total (ps.map (fun p => width b + p))

def chosen (b : Nat) (accepts : Bool) (ps : List Nat) : Nat :=
  discarded b ps +
    if accepts then 4*b + 8 else 6*b + 10 + (ps.length + 1) * width b

def saving (b : Nat) (accepts : Bool) (ds : List Nat) : Nat :=
  discarded b ds + if accepts then 0 else ds.length * width b

theorem discarded_append (b : Nat) (ps ds : List Nat) :
    discarded b (ps ++ ds) = discarded b ps + discarded b ds := by
  induction ps with
  | nil => simp [discarded, total]
  | cons p ps ih =>
    change (width b + p) + discarded b (ps ++ ds) =
      ((width b + p) + discarded b ps) + discarded b ds
    rw [ih]
    omega

-- The additive identity also covers an unchanged choice (ds = []).
theorem selected_cost (b : Nat) (accepts : Bool) (ps ds : List Nat) :
    chosen b accepts (ps ++ ds) = chosen b accepts ps + saving b accepts ds := by
  unfold chosen saving
  rw [discarded_append, List.length_append]
  cases accepts
  · simp only [Bool.false_eq_true, if_false, Nat.add_mul]
    omega
  · simp
    omega

-- One-based positions i and j. ds contains p_i through p_(j-1).
theorem earlier_cost (b i j : Nat) (accepts : Bool) (ps ds : List Nat)
    (posI : ps.length + 1 = i) (posJ : (ps ++ ds).length + 1 = j) (lt : i < j) :
    chosen b accepts (ps ++ ds) = chosen b accepts ps +
      (discarded b ds + if accepts then 0 else (j-i) * width b) ∧
    chosen b accepts ps < chosen b accepts (ps ++ ds) := by
  rw [List.length_append] at posJ
  have len : j-i = ds.length := by omega
  constructor
  · rw [len]
    exact selected_cost b accepts ps ds
  · rw [selected_cost]
    cases ds with
    | nil => simp at len; omega
    | cons p tail =>
      have h : discarded b (p :: tail) = (width b + p) + discarded b tail := rfl
      unfold saving
      rw [h]
      unfold width
      omega

theorem total_repeat (n p : Nat) : total (List.replicate n p) = n * p := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    rw [List.replicate_succ, total, ih, Nat.succ_mul, Nat.add_comm]

theorem uniform (b p n : Nat) (accepts : Bool) :
    saving b accepts (List.replicate n p) =
      n * (width b + p + if accepts then 0 else width b) := by
  unfold saving discarded
  rw [List.map_replicate, total_repeat, List.length_replicate]
  rw [Nat.mul_add n (width b + p)]
  cases accepts <;> simp

theorem gap56 (ps : List Nat) :
    chosen 3 false (ps ++ [4, 4]) = chosen 3 false ps + 56 :=
  selected_cost 3 false ps [4, 4]

theorem gap32 (ps : List Nat) :
    chosen 3 true (ps ++ [4, 4]) = chosen 3 true ps + 32 :=
  selected_cost 3 true ps [4, 4]

/- An executable abstract search. States are natural-number indices; their
   b most relevant bits are read from bit b-1 down to bit zero. The source
   encoding ensures that state indices are below 2^b. -/
inductive Symbol where
  | zero | one | mark | blank
  deriving DecidableEq, Repr

inductive Dir where
  | left | stay | right
  deriving DecidableEq, Repr

structure Action where
  write : Symbol
  dir : Dir
  dst : Nat
  deriving DecidableEq, Repr

structure Row where
  src : Nat
  read : Symbol
  action : Action

structure Program where
  bits : Nat
  final : Nat → Bool
  table : List Row

structure Config where
  state : Nat
  head : Int
  tape : Int → Symbol
  log : List Dir

def advance (c : Config) (a : Action) : Config :=
  let d : Int := match a.dir with
    | .left => -1
    | .stay => 0
    | .right => 1
  ⟨a.dst, c.head + d, fun i => if i = c.head then a.write else c.tape i,
    c.log ++ [a.dir]⟩

-- Equal source codes give b+1, the position used for a symbol mismatch.
def mismatch (q r : Nat) : Nat → Nat
  | 0 => 1
  | k+1 => if q.testBit k = r.testBit k then mismatch q r k + 1 else 1

theorem mismatch_self (q b : Nat) : mismatch q q b = b + 1 := by
  induction b with
  | zero => rfl
  | succ b ih => simp [mismatch, ih]

theorem mismatch_bounds (q r b : Nat) :
    1 ≤ mismatch q r b ∧ mismatch q r b ≤ b + 1 := by
  induction b with
  | zero => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  | succ b ih =>
    rw [mismatch]
    cases Bool.decEq (q.testBit b) (r.testBit b) with
    | isTrue eq =>
      rw [if_pos eq]
      exact ⟨Nat.le_add_left 1 _, Nat.succ_le_succ ih.2⟩
    | isFalse neq =>
      rw [if_neg neq]
      exact ⟨Nat.le_refl _, Nat.le_add_left 1 _⟩

abbrev Read := Symbol → Symbol → Bool

-- New true entries may be added to the read predicate, never removed.
def Extends (base alt : Read) : Prop :=
  ∀ requested actual, base requested actual = true → alt requested actual = true

def hit (test : Read) (c : Config) (r : Row) : Bool :=
  decide (r.src = c.state) && test r.read (c.tape c.head)

structure Selection where
  ps : List Nat
  act : Option Action
  deriving DecidableEq, Repr

def skip (p : Nat) (s : Selection) : Selection := ⟨p :: s.ps, s.act⟩

def search (b : Nat) (test : Read) (c : Config) : List Row → Selection
  | [] => ⟨[], none⟩
  | r :: rs =>
    if hit test c r then ⟨[], some r.action⟩
    else skip (mismatch c.state r.src b) (search b test c rs)

def Earlier (alt base : Selection) : Prop :=
  alt = base ∨ (alt.act.isSome = true ∧
    ∃ p ds, base.ps = alt.ps ++ (p :: ds))

theorem first_match (b : Nat) (base alt : Read) (ext : Extends base alt)
    (c : Config) (rs : List Row) :
    Earlier (search b alt c rs) (search b base c rs) := by
  induction rs with
  | nil => exact Or.inl rfl
  | cons r rs ih =>
    have extendsHit : hit base c r = true → hit alt c r = true := by
      simp only [hit, Bool.and_eq_true]
      exact fun h => ⟨h.1, ext _ _ h.2⟩
    rw [search, search]
    by_cases hb : hit base c r = true
    · rw [if_pos hb, if_pos (extendsHit hb)]
      exact Or.inl rfl
    rw [if_neg hb]
    by_cases ha : hit alt c r = true
    · rw [if_pos ha]
      exact Or.inr ⟨rfl, mismatch c.state r.src b, (search b base c rs).ps, rfl⟩
    rw [if_neg ha]
    rcases ih with eq | ⟨someAct, p, ds, h⟩
    · rw [eq]
      exact Or.inl rfl
    · exact Or.inr ⟨someAct, p, ds, by simp only [skip, h, List.cons_append]⟩

def price (m : Program) (s : Selection) : Nat :=
  match s.act with
  | none => discarded m.bits s.ps + 1
  | some a => chosen m.bits (m.final a.dst) s.ps

def gap (m : Program) (base alt : Selection) : Nat :=
  match base.act with
  | none => 0
  | some a => saving m.bits (m.final a.dst) (base.ps.drop alt.ps.length)

theorem same_action_cost (m : Program) (base alt : Selection)
    (earlier : Earlier alt base) (same : base.act = alt.act) :
    price m base = price m alt + gap m base alt := by
  rcases earlier with eq | ⟨hitAlt, p, ds, h⟩
  · subst alt
    cases h : base.act <;> simp [gap, h, saving, discarded, total]
  · cases act : alt.act with
    | none => simp [act] at hitAlt
    | some a =>
      simp only [price, gap, same, act, h, List.drop_left]
      exact selected_cost _ _ _ _

inductive Phase where
  | ready | accept | reject
  deriving DecidableEq, Repr

structure Execution where
  views : List (Phase × Config)
  cost : Nat

def selectRow (m : Program) (test : Read) (c : Config) :=
  search m.bits test c m.table

-- Fuel bounds simulated steps, not microsteps. Exhaustion in a nonfinal
-- state yields a READY observation, never a fabricated rejection.
def run (m : Program) (test : Read) : Nat → Config → Execution
  | 0, c => ⟨[(if m.final c.state then .accept else .ready, c)], 0⟩
  | n+1, c =>
    if m.final c.state then ⟨[(.accept, c)], 0⟩
    else
      let s := selectRow m test c
      match s.act with
      | none => ⟨[(.ready, c), (.reject, c)], price m s⟩
      | some a =>
        let rest := run m test n (advance c a)
        ⟨(.ready, c) :: rest.views, price m s + rest.cost⟩

-- Only actions at configurations reached along the baseline are compared.
-- The predicate also requires agreement when the baseline finds no row.
def Aligned (m : Program) (base alt : Read) : Nat → Config → Prop
  | 0, _ => True
  | n+1, c =>
    if m.final c.state then True
    else
      let s := selectRow m base c
      s.act = (selectRow m alt c).act ∧
        match s.act with
        | none => True
        | some a => Aligned m base alt n (advance c a)

-- One (target acceptance flag, omitted mismatch positions) per action.
abbrev Segment := Bool × List Nat

def segments (m : Program) (base alt : Read) : Nat → Config → List Segment
  | 0, _ => []
  | n+1, c =>
    if m.final c.state then []
    else
      let s := selectRow m base c
      match s.act with
      | none => []
      | some a =>
        (m.final a.dst, s.ps.drop (selectRow m alt c).ps.length) ::
          segments m base alt n (advance c a)

def sumSaved (b : Nat) : List Segment → Nat
  | [] => 0
  | (accepts, ds) :: xs => saving b accepts ds + sumSaved b xs

theorem trace_cost (m : Program) (base alt : Read) (ext : Extends base alt)
    (n : Nat) (c : Config) (agreement : Aligned m base alt n c) :
    (run m base n c).views = (run m alt n c).views ∧
    (run m base n c).cost =
      (run m alt n c).cost + sumSaved m.bits (segments m base alt n c) := by
  induction n generalizing c with
  | zero => exact ⟨rfl, rfl⟩
  | succ n ih =>
    by_cases hf : m.final c.state = true
    · simp [run, segments, hf, sumSaved]
    simp only [Aligned, hf, if_false] at agreement
    obtain ⟨same, tail⟩ := agreement
    have cost := same_action_cost m (selectRow m base c) (selectRow m alt c)
      (first_match m.bits base alt ext c m.table) same
    cases ha : (selectRow m base c).act with
    | none =>
      have hb := same.symm.trans ha
      simp only [gap, ha, Nat.add_zero] at cost
      simp [run, segments, hf, ha, hb, cost, sumSaved]
    | some a =>
      have hb := same.symm.trans ha
      simp only [ha] at tail
      obtain ⟨eqViews, eqCost⟩ := ih (advance c a) tail
      simp only [gap, ha] at cost
      simp only [run, segments, hf, Bool.false_eq_true, if_false, ha, hb, eqViews, sumSaved]
      constructor
      · exact True.intro
      · omega

theorem count56 (xs : List Segment)
    (shape : ∀ x ∈ xs, x.2 = [] ∨ x = (false, [4,4])) :
    sumSaved 3 xs = (xs.count (false,[4,4])) * 56 := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have tail := ih (fun y hy => shape y (List.mem_cons_of_mem x hy))
    rcases shape x (List.mem_cons_self _ _) with same | changed
    · obtain ⟨flag, ds⟩ := x
      change ds = [] at same
      subst ds
      cases flag <;> simp [sumSaved, saving, discarded, total, List.count_cons, tail]
    · subst x
      have value : saving 3 false [4,4] = 56 := rfl
      simp [sumSaved, value, List.count_cons, tail]
      omega

theorem trace56 (m : Program) (base alt : Read) (ext : Extends base alt)
    (n : Nat) (c : Config) (agreement : Aligned m base alt n c)
    (bits : m.bits = 3)
    (shape : ∀ x ∈ segments m base alt n c, x.2 = [] ∨ x = (false,[4,4])) :
    (run m base n c).cost = (run m alt n c).cost +
      ((segments m base alt n c).count (false,[4,4])) * 56 := by
  have h := (trace_cost m base alt ext n c agreement).2
  rw [bits, count56 _ shape] at h
  exact h

/- Self-contained examples. The tables below are synthetic. Symbols zero,
   one and blank occur in the program, with mark reserved for rejection. -/
namespace Examples

def exactRead : Read := fun requested actual => decide (requested = actual)

def looseRead : Read := fun requested actual =>
  exactRead requested actual || decide (requested = .zero ∧ actual = .blank)

theorem relaxed : Extends exactRead looseRead := by
  intro requested actual h
  simp [looseRead, h]

def initial : Config := ⟨0, 0, fun _ => .blank, []⟩

-- Rows 1..6 have a different source, and are rejected at bits 3,2,2,1,1,1.
-- Row 8 can disagree at the symbol (source 0), or at bit 1 (source 6).
def demo (source8 target : Nat) (firstWrite : Symbol := .one) : Program :=
  let earlierRows := [1,2,3,4,5,6].map fun q =>
    Row.mk q .zero ⟨.blank, .stay, 0⟩
  ⟨3, fun q => decide (q = 7), earlierRows ++
    [⟨0, .zero, ⟨firstWrite, .left, target⟩⟩,
     ⟨source8, .one, ⟨.blank, .stay, 0⟩⟩,
     ⟨0, .blank, ⟨.one, .left, target⟩⟩]⟩

def loopTable := demo 0 0
def mixedTable := demo 6 7

example : (selectRow loopTable exactRead initial).ps = [3,2,2,1,1,1,4,4] := by decide
example : (selectRow loopTable looseRead initial).ps = [3,2,2,1,1,1] := by decide
example : (run loopTable exactRead 3 initial).cost = 750 := by decide
example : (run loopTable looseRead 3 initial).cost = 582 := by decide
example : segments loopTable exactRead looseRead 3 initial =
    [(false,[4,4]), (false,[4,4]), (false,[4,4])] := by decide

theorem loop_agrees : Aligned loopTable exactRead looseRead 3 initial := by
  exact ⟨rfl, ⟨rfl, ⟨rfl, True.intro⟩⟩⟩

example : (run loopTable exactRead 3 initial).views =
    (run loopTable looseRead 3 initial).views :=
  (trace_cost loopTable exactRead looseRead relaxed 3 initial loop_agrees).1

example : (run loopTable exactRead 3 initial).cost =
    (run loopTable looseRead 3 initial).cost + 3 * 56 := by
  have shape : ∀ x ∈ segments loopTable exactRead looseRead 3 initial,
      x.2 = [] ∨ x = (false,[4,4]) := by
    change ∀ x ∈ ([(false,[4,4]), (false,[4,4]), (false,[4,4])] : List Segment),
      x.2 = [] ∨ x = (false,[4,4])
    simp
  exact trace56 loopTable exactRead looseRead relaxed 3 initial loop_agrees rfl shape

-- The accepting row does not incur the return traversal.
example : segments mixedTable exactRead looseRead 2 initial = [(true,[4,1])] := by decide
example : (run mixedTable exactRead 2 initial).cost = 131 := by decide
example : (run mixedTable looseRead 2 initial).cost = 102 := by decide
example : (run mixedTable exactRead 2 initial).views =
    (run mixedTable looseRead 2 initial).views :=
  (trace_cost mixedTable exactRead looseRead relaxed 2 initial ⟨rfl, True.intro⟩).1

-- A mixed interval followed by a continuation saves 29 + 24 = 53.
example : (run (demo 6 0) exactRead 1 initial).cost = 247 := by decide
example : (run (demo 6 0) looseRead 1 initial).cost = 194 := by decide

-- An exhausted search adds one final transition and takes no logical step.
def absent : Config := {initial with tape := fun _ => .mark}
example : (run loopTable exactRead 1 absent).cost = 131 := by decide
example : (run loopTable exactRead 1 absent).views = [(.ready, absent), (.reject, absent)] := rfl
example : (run loopTable exactRead 0 absent).views = [(.ready, absent)] := rfl

-- Same movement, destination and price gap, different write. Relaxing the
-- guard alone does not guarantee preservation of the logical trace.
def bad := demo 0 0 .zero
example : (run bad exactRead 1 initial).cost = (run bad looseRead 1 initial).cost + 56 := by
  decide
example : ¬ Aligned bad exactRead looseRead 1 initial := by
  intro claim
  have different : (selectRow bad exactRead initial).act ≠
      (selectRow bad looseRead initial).act := by decide
  exact different claim.1
example : (run bad exactRead 1 initial).views ≠ (run bad looseRead 1 initial).views := by
  intro eq
  have observed := congrArg (fun xs : List (Phase × Config) =>
    xs.map (fun v => v.2.tape 0)) eq
  change [Symbol.blank, .one] = [Symbol.blank, .zero] at observed
  cases observed

end Examples

#print axioms MTU.Cost.earlier_cost
#print axioms MTU.Cost.uniform
#print axioms MTU.Cost.gap56
#print axioms MTU.Cost.gap32
#print axioms MTU.Cost.mismatch_bounds
#print axioms MTU.Cost.first_match
#print axioms MTU.Cost.same_action_cost
#print axioms MTU.Cost.trace_cost
#print axioms MTU.Cost.trace56
#print axioms MTU.Cost.Examples.loop_agrees
end MTU.Cost
