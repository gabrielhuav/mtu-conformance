import Cost

/- Cost of the blank-check intervention. All source words are binary.
   This imports the old phase prices and the executable forward semantics. -/
namespace MTU.Repair
open MTU.Cost MTU.Cost.Examples

def skipZero : Action := ⟨.zero, .right, 1⟩
def takeOne : Action := ⟨.one, .right, 2⟩
def finish : Action := ⟨.blank, .left, 3⟩

def slide : Program :=
  ⟨2, fun q => decide (q = 2), [⟨0,.zero,skipZero⟩,⟨1,.zero,skipZero⟩,⟨1,.one,takeOne⟩]⟩

def fixed : Program :=
  ⟨2, fun q => decide (q = 3), slide.table ++ [⟨2,.blank,finish⟩]⟩

def cost (m : Program) (fuel : Nat) (c : Config) := (run m exactRead fuel c).cost

def atCell (q : Nat) (a : Symbol) : Config := ⟨q, 0, fun _ => a, []⟩

theorem locality (m : Program) (c : Config) (q : Nat) (a : Symbol)
    (state : c.state = q) (read : c.tape c.head = a) :
    selectRow m exactRead c = selectRow m exactRead (atCell q a) := by
  unfold selectRow
  generalize m.table = rows
  induction rows with
  | nil => rfl
  | cons h t ih =>
    rw [search, search, ih]
    simp only [hit, state, read, atCell]

def tickPrice (m : Program) (n : Nat) (c : Config) (q : Nat) (a : Symbol) :=
  let s := selectRow m exactRead (atCell q a)
  match s.act with
  | none => price m s
  | some r => price m s + cost m n (advance c r)

theorem tick (m : Program) (n : Nat) (c : Config) (q : Nat) (a : Symbol)
    (state : c.state = q) (read : c.tape c.head = a) (active : m.final q = false) :
    cost m (n+1) c = tickPrice m n c q a := by
  unfold cost
  rw [run, state, active, if_neg (by decide), locality m c q a state read]
  unfold tickPrice
  cases h : (selectRow m exactRead (atCell q a)).act <;> simp [h, cost]

theorem done (m : Program) (n : Nat) (c : Config) (accept : m.final c.state = true) :
    cost m n c = 0 := by
  cases n with
  | zero => rfl
  | succ n => simp only [cost, run, accept, if_true]

def bit (a : Bool) : Symbol := if a then .one else .zero

-- Remaining input from the current head. No condition is needed on cells
-- strictly to the left, or on the previously recorded movement log.
def suffix (c : Config) (w : List Bool) : Prop :=
  ∀ i : Nat, c.tape (c.head + (i : Int)) = (w[i]?.map bit).getD .blank

theorem first (c : Config) (w : List Bool) (h : suffix c w) :
    c.tape c.head = (w[0]?.map bit).getD .blank := by
  simpa using h 0

theorem firstBit (c : Config) (b : Bool) (w : List Bool) (h : suffix c (b::w)) :
    c.tape c.head = bit b := by
  simpa using first c (b::w) h

theorem next (c : Config) (b : Bool) (w : List Bool) (h : suffix c (b::w))
    (a : Action) (right : a.dir = .right) : suffix (advance c a) w := by
  intro i
  have ne : c.head + 1 + (i : Int) ≠ c.head := by omega
  have eq : c.head + 1 + (i : Int) = c.head + ((i+1 : Nat) : Int) := by omega
  simp only [advance, right, if_neg ne]
  rw [eq, h (i+1)]
  simp

-- A first one after at least one zero. The cost depends only on whether
-- the next cell is blank. The extra unit of fuel pays for a missing rule.
theorem afterOne (c : Config) (w : List Bool) (n : Nat) (st : c.state = 2)
    (h : suffix c w) :
    cost fixed (n+1) c = if w = [] then 49 else 47 := by
  cases w with
  | nil =>
    rw [tick fixed n c 2 .blank st (first c [] h) rfl]
    change 49 + cost fixed n (advance c finish) = 49
    rw [done fixed n (advance c finish) rfl]
  | cons b w =>
    cases b <;> rw [tick fixed n c 2 _ st (firstBit c _ _ h) rfl] <;> rfl

def deltaTail : List Bool → Nat
  | [] => 11
  | false::w => deltaTail w
  | true::w => if w = [] then 85 else 83

def delta : List Bool → Nat
  | false::w => deltaTail w
  | _ => 11

theorem tailCost (w : List Bool) (c : Config) (state : c.state = 1) (h : suffix c w) :
    cost fixed (w.length+2) c = cost slide (w.length+2) c + deltaTail w := by
  induction w generalizing c with
  | nil =>
    rw [List.length_nil, tick fixed 1 c 1 .blank state (first c [] h) rfl,
        tick slide 1 c 1 .blank state (first c [] h) rfl]
    rfl
  | cons b w ih =>
    cases b with
    | false =>
      rw [List.length_cons, tick fixed (w.length+2) c 1 .zero state (firstBit c _ _ h) rfl,
          tick slide (w.length+2) c 1 .zero state (firstBit c _ _ h) rfl]
      change 54 + cost fixed (w.length+2) (advance c skipZero) =
        54 + cost slide (w.length+2) (advance c skipZero) + deltaTail w
      rw [ih (advance c skipZero) rfl (next c false w h skipZero rfl), Nat.add_assoc]
    | true =>
      rw [List.length_cons, tick fixed (w.length+2) c 1 .one state (firstBit c _ _ h) rfl,
          tick slide (w.length+2) c 1 .one state (firstBit c _ _ h) rfl]
      change 77 + cost fixed (w.length+2) (advance c takeOne) =
        41 + cost slide (w.length+2) (advance c takeOne) + deltaTail (true::w)
      rw [afterOne (advance c takeOne) w (w.length+1) rfl (next c true w h takeOne rfl),
          done slide (w.length+2) (advance c takeOne) rfl]
      cases w <;> rfl

theorem repairCost (w : List Bool) (c : Config) (state : c.state = 0) (h : suffix c w) :
    cost fixed (w.length+2) c = cost slide (w.length+2) c + delta w := by
  cases w with
  | nil =>
    rw [List.length_nil, tick fixed 1 c 0 .blank state (first c [] h) rfl,
        tick slide 1 c 0 .blank state (first c [] h) rfl]
    rfl
  | cons b w =>
    cases b with
    | true =>
      rw [List.length_cons, tick fixed (w.length+2) c 0 .one state (firstBit c _ _ h) rfl,
          tick slide (w.length+2) c 0 .one state (firstBit c _ _ h) rfl]
      rfl
    | false =>
      rw [List.length_cons, tick fixed (w.length+2) c 0 .zero state (firstBit c _ _ h) rfl,
          tick slide (w.length+2) c 0 .zero state (firstBit c _ _ h) rfl]
      change 32 + cost fixed (w.length+2) (advance c skipZero) =
        32 + cost slide (w.length+2) (advance c skipZero) + deltaTail w
      rw [tailCost w (advance c skipZero) rfl (next c false w h skipZero rfl), Nat.add_assoc]

#print axioms MTU.Repair.repairCost
end MTU.Repair
