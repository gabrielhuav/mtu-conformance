import Contracts

/- Minimum disclosure for certifying a strict direction of change.
   A cell can help the lower bound on S, on -H, on both, or on neither.
   Here k is a nonnegative integral margin. -/
namespace MTU.Contracts

inductive Credit where
  | shared | sim | task | neither
  deriving DecidableEq, Repr

open Credit

def classify (first second : Bool) : Credit :=
  if first then (if second then shared else sim)
  else (if second then task else neither)

-- Unknown cells do not appear among the credits available for disclosure.
def rowCredits (r : Row) : List Credit :=
  (match r.old with
   | none => []
   | some u => [classify (u != r.source) (u == r.task)]) ++
  (match r.new with
   | none => []
   | some v => [classify (v == r.source) (v != r.task)])

def credits : List Row → List Credit
  | [] => []
  | r :: rs => rowCredits r ++ credits rs

def n (kind : Credit) : List Credit → Nat
  | [] => 0
  | x :: xs => (if x = kind then 1 else 0) + n kind xs

private theorem n_append (kind : Credit) (xs ys : List Credit) :
    n kind (xs ++ ys) = n kind xs + n kind ys := by
  induction xs with
  | nil => simp [n]
  | cons x xs ih =>
    change (if x = kind then 1 else 0) + n kind (xs ++ ys) =
      ((if x = kind then 1 else 0) + n kind xs) + n kind ys
    rw [ih, Nat.add_assoc]

private theorem oneRow (r : Row) :
    agree r (left r) + conflict r (left r) + 1 =
        ((n shared (rowCredits r) + n sim (rowCredits r) : Nat) : Int) ∧
    conflict r (left r) - agree r (right r) + 1 =
        ((n shared (rowCredits r) + n task (rowCredits r) : Nat) : Int) := by
  rcases r with ⟨t,m,u,v⟩
  cases t <;> cases m <;> rcases u with (_|(_|_)) <;>
    rcases v with (_|(_|_)) <;> decide

/-- Each individual lower bound starts at minus the number of rows.
    The same shared credit improves both bounds. -/
theorem lowerBounds (rs : List Row) :
    gLo rs + cLo rs + rs.length =
        ((n shared (credits rs) + n sim (credits rs) : Nat) : Int) ∧
    cLo rs - gHi rs + rs.length =
        ((n shared (credits rs) + n task (credits rs) : Nat) : Int) := by
  induction rs with
  | nil => decide
  | cons r rs ih =>
    have a := oneRow r
    simp only [credits,n_append,List.length_cons,gLo,cLo,gHi,total] at ih ⊢
    omega

def sufficient (D : Nat) (xs : List Credit) : Prop :=
  D ≤ n shared xs + n sim xs ∧ D ≤ n shared xs + n task xs

def forced (rs : List Row) (k : Nat) : Prop :=
  ∀ s t : Int, attainable rs s t → (k : Int) ≤ s ∧ t ≤ -(k : Int)

theorem forced_iff (rs : List Row) (k : Nat) :
    forced rs k ↔ sufficient (rs.length+k) (credits rs) := by
  have bounds := lowerBounds rs
  unfold sufficient
  constructor
  · intro h
    have b := orderedBox rs
    have a : inBox rs (gLo rs) (cLo rs) := by unfold inBox; omega
    have d : inBox rs (gHi rs) (cLo rs) := by unfold inBox; omega
    have i := (h _ _ ((rectangle rs _ _).mpr ⟨_,_,a,rfl,rfl⟩)).1
    have j := (h _ _ ((rectangle rs _ _).mpr ⟨_,_,d,rfl,rfl⟩)).2
    omega
  · intro h s t hst
    obtain ⟨g,c,b,hs,ht⟩ := (rectangle rs s t).mp hst
    unfold inBox at b
    omega

private theorem n_le (kind : Credit) (xs ys : List Credit) (h : ys.Sublist xs) :
    n kind ys ≤ n kind xs := by
  induction h with
  | slnil => exact Nat.le_refl _
  | cons x h ih => simp only [n]; omega
  | cons₂ x h ih => simp only [n]; omega

private theorem length_bound (xs : List Credit) :
    n shared xs + n sim xs + n task xs ≤ xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih => cases x <;> simp [n] <;> omega

-- Select exactly the requested numbers of useful cells, without reusing a position.
private theorem selectCounts (xs : List Credit) (s a b : Nat)
    (hs : s ≤ n shared xs) (ha : a ≤ n sim xs) (hb : b ≤ n task xs) :
    ∃ ys, ys.Sublist xs ∧ n shared ys = s ∧ n sim ys = a ∧ n task ys = b ∧
      ys.length = s+a+b := by
  induction xs generalizing s a b with
  | nil =>
    simp [n] at hs ha hb
    subst s a b
    exact ⟨[],.slnil,rfl,rfl,rfl,rfl⟩
  | cons x xs ih =>
    by_cases possible : s ≤ n shared xs ∧ a ≤ n sim xs ∧ b ≤ n task xs
    · obtain ⟨ys,h,rest⟩ := ih s a b possible.1 possible.2.1 possible.2.2
      exact ⟨ys,.cons _ h,rest⟩
    cases x <;> simp [n] at hs ha hb
    · obtain ⟨ys,h,rest⟩ := ih (s-1) a b (by omega) ha hb
      exact ⟨shared::ys,.cons₂ _ h,by simp [n]; omega⟩
    · obtain ⟨ys,h,rest⟩ := ih s (a-1) b hs (by omega) hb
      exact ⟨sim::ys,.cons₂ _ h,by simp [n]; omega⟩
    · obtain ⟨ys,h,rest⟩ := ih s a (b-1) hs ha (by omega)
      exact ⟨task::ys,.cons₂ _ h,by simp [n]; omega⟩
    · exact False.elim (possible ⟨hs,ha,hb⟩)

/-- For a known feasible pool of credits, a smallest sufficient sublist exists. -/
theorem minimum (xs : List Credit) (D : Nat) (h : sufficient D xs) :
    let m := 2*D - min D (n shared xs)
    (∃ ys, ys.Sublist xs ∧ sufficient D ys ∧ ys.length = m) ∧
    (∀ zs, zs.Sublist xs → sufficient D zs → m ≤ zs.length) := by
  dsimp only
  unfold sufficient at *
  constructor
  · let q := min D (n shared xs)
    obtain ⟨ys,sub,hy⟩ := selectCounts xs q (D-q) (D-q)
      (by dsimp [q]; omega) (by dsimp [q]; omega) (by dsimp [q]; omega)
    refine ⟨ys,sub,?_⟩
    dsimp [q] at hy
    omega
  · intro zs sub hz
    have l := length_bound zs
    have r := n_le shared xs zs sub
    omega


-- A disclosure may suppress recorded cells, never change a verdict or a reference.
inductive Disclosure : List Row → List Row → Prop
  | nil : Disclosure [] []
  | cons (r : Row) (u v : Option Bool) {rs xs : List Row}
      (old : u = none ∨ u = r.old) (new : v = none ∨ v = r.new)
      (tail : Disclosure rs xs) :
      Disclosure (r::rs) ({r with old := u, new := v}::xs)

private def emit (f : Bool → Credit) : Option Bool → List Credit
  | none => []
  | some x => [f x]

private theorem pickCell (f : Bool → Credit) (x : Option Bool) (xs ys : List Credit)
    (h : ys.Sublist (emit f x ++ xs)) :
    ∃ y zs, (y = none ∨ y = x) ∧ zs.Sublist xs ∧ ys = emit f y ++ zs := by
  cases x with
  | none => exact ⟨none,ys,Or.inl rfl,h,rfl⟩
  | some v =>
    change ys.Sublist (f v :: xs) at h
    cases h with
    | cons _ tail => exact ⟨none,_,Or.inl rfl,tail,rfl⟩
    | cons₂ _ tail => exact ⟨some v,_,Or.inr rfl,tail,rfl⟩

private theorem emitSub (f : Bool → Credit) {x y : Option Bool} {xs ys : List Credit}
    (known : y = none ∨ y = x) (h : ys.Sublist xs) :
    (emit f y ++ ys).Sublist (emit f x ++ xs) := by
  rcases known with e|e <;> subst y <;> cases x <;> simp only [emit,List.cons_append,List.nil_append]
  · exact h
  · exact .cons _ h
  · exact h
  · exact .cons₂ _ h

private theorem credit_split (r : Row) (rs : List Row) :
    credits (r::rs) =
      emit (fun u => classify (u != r.source) (u == r.task)) r.old ++
        (emit (fun v => classify (v == r.source) (v != r.task)) r.new ++ credits rs) := by
  cases r with
  | mk t m u v => cases u <;> cases v <;> rfl

theorem realize (rs : List Row) (ys : List Credit) (h : ys.Sublist (credits rs)) :
    ∃ xs, Disclosure rs xs ∧ credits xs = ys := by
  induction rs generalizing ys with
  | nil =>
    change ys.Sublist [] at h
    cases h
    exact ⟨[],.nil,rfl⟩
  | cons r rs ih =>
    rw [credit_split] at h
    obtain ⟨u,zs,hu,hz,ey⟩ := pickCell _ _ _ _ h
    obtain ⟨v,ws,hv,hw,ez⟩ := pickCell _ _ _ _ hz
    obtain ⟨xs,hx,ex⟩ := ih ws hw
    exact ⟨_,.cons r u v hu hv hx,by rw [credit_split,ey,ez,ex]⟩

theorem disclosure_sub {rs xs : List Row} (h : Disclosure rs xs) :
    xs.length = rs.length ∧ (credits xs).Sublist (credits rs) := by
  induction h with
  | nil => exact ⟨rfl,.slnil⟩
  | cons r u v hu hv _ ih =>
    constructor
    · simp [ih.1]
    · rw [credit_split,credit_split]
      exact emitSub _ hu (emitSub _ hv ih.2)

/-- Sharp cardinality measured in revealed cells, with references and rows held fixed. -/
theorem minimumDisclosure (rs : List Row) (k : Nat) (h : forced rs k) :
    let m := 2*(rs.length+k) - min (rs.length+k) (n shared (credits rs))
    (∃ xs, Disclosure rs xs ∧ forced xs k ∧ (credits xs).length = m) ∧
    (∀ zs, Disclosure rs zs → forced zs k → m ≤ (credits zs).length) := by
  obtain ⟨⟨ys,sub,valid,size⟩,optimal⟩ :=
    minimum _ _ ((forced_iff rs k).mp h)
  obtain ⟨xs,hx,ex⟩ := realize rs ys sub
  constructor
  · refine ⟨xs,hx,(forced_iff xs k).mpr ?_,by rw [ex]; exact size⟩
    rw [(disclosure_sub hx).1,ex]
    exact valid
  · intro zs hz hk
    apply optimal _ (disclosure_sub hz).2
    rw [← (disclosure_sub hz).1]
    exact (forced_iff zs k).mp hk

end MTU.Contracts

#print axioms MTU.Contracts.rectangle
#print axioms MTU.Contracts.parity
#print axioms MTU.Contracts.recorded
#print axioms MTU.Contracts.all_iff
#print axioms MTU.Contracts.some_iff
#print axioms MTU.Contracts.tradeoff_iff
#print axioms MTU.Contracts.allCheck_spec
#print axioms MTU.Contracts.someCheck_spec
#print axioms MTU.Contracts.tradeoffCheck_spec
#print axioms MTU.Contracts.lowerBounds
#print axioms MTU.Contracts.forced_iff
#print axioms MTU.Contracts.minimum

#print axioms MTU.Contracts.minimumDisclosure
