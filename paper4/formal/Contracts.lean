import Std

/- Simultaneous non-regression for two binary verdict contracts.
   The two target labels are known. Either measured verdict may be missing.
   Every absent cell may take either value, independently of the other cells.
   This is a finite, deterministic result about records, not a probability model.
   Lean 4.12.0, standard library only. -/

namespace MTU.Contracts

structure Row where
  task : Bool
  source : Bool
  old : Option Bool
  new : Option Bool
  deriving Repr

def err (ref observed : Bool) : Int := if ref = observed then 0 else 1

def fits (cell : Option Bool) (answer : Bool) : Prop :=
  cell = none ∨ cell = some answer

-- Positive gains mean fewer errors in the new column.
def gain (ref u v : Bool) : Int := err ref u - err ref v

def attainable : List Row → Int → Int → Prop
  | [], s, t => s = 0 ∧ t = 0
  | r :: rs, s, t =>
    ∃ u v, fits r.old u ∧ fits r.new v ∧
      attainable rs (s - gain r.source u v) (t - gain r.task u v)

def low (ref : Bool) : Option Bool → Int
  | none => 0
  | some b => err ref b

def high (ref : Bool) : Option Bool → Int
  | none => 1
  | some b => err ref b

def left (r : Row) := low r.source r.old - high r.source r.new
def right (r : Row) := high r.source r.old - low r.source r.new

-- The agreement stratum G and the conflict stratum C each accumulate
-- source gain. On a conflict row the task gain reverses the sign.
def agree (r : Row) (n : Int) := if r.task = r.source then n else 0
def conflict (r : Row) (n : Int) := if r.task = r.source then 0 else n

def total (f : Row → Int) : List Row → Int
  | [] => 0
  | r :: rs => f r + total f rs

def gLo := total (fun r => agree r (left r))
def gHi := total (fun r => agree r (right r))
def cLo := total (fun r => conflict r (left r))
def cHi := total (fun r => conflict r (right r))

def inBox (rs : List Row) (g c : Int) : Prop :=
  gLo rs ≤ g ∧ g ≤ gHi rs ∧ cLo rs ≤ c ∧ c ≤ cHi rs

private theorem permitted (m : Bool) (x : Option Bool) (e : Int) :
    (∃ b, fits x b ∧ err m b = e) ↔ low m x ≤ e ∧ e ≤ high m x := by
  cases x with
  | none =>
    simp only [low,high]
    constructor
    · rintro ⟨b,_,rfl⟩
      unfold err
      split <;> omega
    · rintro ⟨hl,hh⟩
      by_cases h : e = 0
      · exact ⟨m,Or.inl rfl,by simp [err,h]⟩
      · have h1 : e = 1 := by omega
        exact ⟨!m,Or.inl rfl,by cases m <;> simp [err,h1]⟩
  | some b =>
    simp only [low,high]
    constructor
    · rintro ⟨v,h,rfl⟩
      simp [fits] at h
      subst v
      exact ⟨Int.le_refl _,Int.le_refl _⟩
    · rintro ⟨l,h⟩
      exact ⟨b,Or.inr rfl,by omega⟩

private theorem ordered (m : Bool) (x : Option Bool) : low m x ≤ high m x := by
  cases x <;> simp [low,high]

private theorem bounds (r : Row) : left r ≤ right r := by
  have h₁ := ordered r.source r.old
  have h₂ := ordered r.source r.new
  unfold left right
  omega

-- Decompose an integer inside the sum of two inclusive integer intervals.
private theorem splitSum {a b c d n : Int} (ab : a ≤ b) (cd : c ≤ d)
    (lo : a + c ≤ n) (hi : n ≤ b + d) :
    ∃ z, a ≤ z ∧ z ≤ b ∧ c ≤ n-z ∧ n-z ≤ d := by
  by_cases h : a ≤ n-d
  · exact ⟨n-d,by omega,by omega,by omega,by omega⟩
  · exact ⟨a,by omega,by omega,by omega,by omega⟩

private theorem rowInterval (r : Row) (s : Int) :
    (∃ u v, fits r.old u ∧ fits r.new v ∧ gain r.source u v = s) ↔
    left r ≤ s ∧ s ≤ right r := by
  constructor
  · rintro ⟨u,v,hu,hv,rfl⟩
    have a := (permitted r.source r.old _).mp ⟨u,hu,rfl⟩
    have b := (permitted r.source r.new _).mp ⟨v,hv,rfl⟩
    unfold left right gain
    omega
  · unfold left right
    rintro ⟨l,h⟩
    have k := ordered r.source r.new
    obtain ⟨z,az,zb,cz,zd⟩ := splitSum (n:=s)
      (ordered r.source r.old) (c := -high r.source r.new) (d := -low r.source r.new)
      (by omega) (by omega) (by omega)
    obtain ⟨u,hu,eu⟩ := (permitted r.source r.old z).mpr ⟨az,zb⟩
    obtain ⟨v,hv,ev⟩ := (permitted r.source r.new (z-s)).mpr ⟨by omega,by omega⟩
    exact ⟨u,v,hu,hv,by unfold gain; omega⟩

theorem opposite (m t u v : Bool) (h : m ≠ t) : gain t u v = -gain m u v := by
  cases m <;> cases t <;> cases u <;> cases v <;> simp_all [gain,err]

private theorem rowBox (r : Row) (s t : Int) :
    (∃ u v, fits r.old u ∧ fits r.new v ∧ gain r.source u v = s ∧ gain r.task u v = t) ↔
    ∃ g c, agree r (left r) ≤ g ∧ g ≤ agree r (right r) ∧
      conflict r (left r) ≤ c ∧ c ≤ conflict r (right r) ∧ s = g+c ∧ t = g-c := by
  constructor
  · rintro ⟨u,v,hu,hv,rfl,rfl⟩
    have b := (rowInterval r _).mp ⟨u,v,hu,hv,rfl⟩
    by_cases h : r.task = r.source
    · exact ⟨gain r.source u v,0,by simp [agree,conflict,h,b.1,b.2]⟩
    · have hg := opposite r.source r.task u v (Ne.symm h)
      exact ⟨0,gain r.source u v,by simp [agree,conflict,h,b.1,b.2,hg]⟩
  · rintro ⟨g,c,gl,gh,cl,ch,es,et⟩
    have b : left r ≤ s ∧ s ≤ right r := by
      by_cases h : r.task = r.source <;>
        simp [agree,conflict,h] at gl gh cl ch <;> omega
    obtain ⟨u,v,hu,hv,hs⟩ := (rowInterval r s).mpr b
    refine ⟨u,v,hu,hv,hs,?_⟩
    by_cases h : r.task = r.source
    · simp [conflict,h] at cl ch
      rw [h,hs]
      omega
    · simp [agree,h] at gl gh
      rw [opposite _ _ _ _ (Ne.symm h),hs]
      omega

theorem orderedBox (rs : List Row) : gLo rs ≤ gHi rs ∧ cLo rs ≤ cHi rs := by
  induction rs with
  | nil => simp [gLo,gHi,cLo,cHi,total]
  | cons r rs ih =>
    have b := bounds r
    by_cases h : r.task = r.source <;>
      simp only [gLo,gHi,cLo,cHi,total,agree,conflict,h,if_true,if_false] at ih ⊢ <;> omega

/-- Exact attainable joint gains. All coordinates refer to the same rows.
    Integral G and C are necessary. Independent ranges for s and t lose information. -/
theorem rectangle (rs : List Row) (s t : Int) :
    attainable rs s t ↔ ∃ g c, inBox rs g c ∧ s = g+c ∧ t = g-c := by
  induction rs generalizing s t with
  | nil =>
    constructor
    · rintro ⟨rfl,rfl⟩
      exact ⟨0,0,by simp [inBox,gLo,gHi,cLo,cHi,total]⟩
    · rintro ⟨g,c,h,es,et⟩
      simp [inBox,gLo,gHi,cLo,cHi,total] at h
      simp only [attainable]
      omega
  | cons r rs ih =>
    constructor
    · rintro ⟨u,v,hu,hv,rest⟩
      obtain ⟨g,c,h,es,et⟩ := (ih _ _).mp rest
      obtain ⟨i,j,il,ih',jl,jh,si,tj⟩ :=
        (rowBox r _ _).mp ⟨u,v,hu,hv,rfl,rfl⟩
      refine ⟨i+g,j+c,?_,by omega,by omega⟩
      simp only [inBox,gLo,gHi,cLo,cHi,total] at h ⊢
      omega
    · rintro ⟨g,c,h,es,et⟩
      have ig : agree r (left r) ≤ agree r (right r) := by
        have b := bounds r
        by_cases h : r.task = r.source <;> simp [agree,h,b]
      have ic : conflict r (left r) ≤ conflict r (right r) := by
        have b := bounds r
        by_cases h : r.task = r.source <;> simp [conflict,h,b]
      have box := orderedBox rs
      change (agree r (left r) + gLo rs ≤ g ∧ g ≤ agree r (right r) + gHi rs ∧
        conflict r (left r) + cLo rs ≤ c ∧ c ≤ conflict r (right r) + cHi rs) at h
      obtain ⟨i,il,ih',gl,gh⟩ := splitSum ig box.1 h.1 h.2.1
      obtain ⟨j,jl,jh,cl,ch⟩ := splitSum ic box.2 h.2.2.1 h.2.2.2
      obtain ⟨u,v,hu,hv,si,tj⟩ :=
        (rowBox r (i+j) (i-j)).mpr ⟨i,j,il,ih',jl,jh,rfl,rfl⟩
      exact ⟨u,v,hu,hv,(ih _ _).mpr
        ⟨g-i,c-j,⟨gl,gh,cl,ch⟩,by omega,by omega⟩⟩

/-- Both gains must have the same parity. This formulation avoids division. -/
theorem parity (rs : List Row) {s t : Int} (h : attainable rs s t) :
    (∃ g : Int, s+t = 2*g) ∧ (∃ c : Int, s-t = 2*c) := by
  obtain ⟨g,c,_,hs,ht⟩ := (rectangle rs s t).mp h
  exact ⟨⟨g,by omega⟩,⟨c,by omega⟩⟩

/-- Require at least k units of gain in each contract, for every completion. -/
def All (rs : List Row) (k : Int) : Prop :=
  ∀ s t : Int, attainable rs s t → k ≤ s ∧ k ≤ t

/-- Require at least k units of gain in each contract, for some completion. -/
def SomePair (rs : List Row) (k : Int) : Prop :=
  ∃ s t : Int, attainable rs s t ∧ k ≤ s ∧ k ≤ t

theorem all_iff (rs : List Row) (k : Int) :
    All rs k ↔ k ≤ gLo rs + cLo rs ∧ k ≤ gLo rs - cHi rs := by
  constructor
  · intro h
    have box := orderedBox rs
    have a : inBox rs (gLo rs) (cLo rs) := by unfold inBox; omega
    have b : inBox rs (gLo rs) (cHi rs) := by unfold inBox; omega
    exact ⟨(h _ _ ((rectangle rs _ _).mpr ⟨_,_,a,rfl,rfl⟩)).1,
           (h _ _ ((rectangle rs _ _).mpr ⟨_,_,b,rfl,rfl⟩)).2⟩
  · intro h s t hst
    obtain ⟨g,c,box,hs,ht⟩ := (rectangle rs s t).mp hst
    unfold inBox at box
    omega

theorem some_iff (rs : List Row) (k : Int) :
    SomePair rs k ↔
      k ≤ gHi rs ∧ k ≤ gHi rs - cLo rs ∧ k ≤ gHi rs + cHi rs := by
  constructor
  · rintro ⟨s,t,hst,ks,kt⟩
    obtain ⟨g,c,box,hs,ht⟩ := (rectangle rs s t).mp hst
    unfold inBox at box
    omega
  · intro h
    have a := orderedBox rs
    -- The closest point to 0 in the conflict interval is optimal.
    let c := if 0 < cLo rs then cLo rs else if cHi rs < 0 then cHi rs else 0
    have best : cLo rs ≤ c ∧ c ≤ cHi rs ∧
        k ≤ gHi rs+c ∧ k ≤ gHi rs-c := by
      dsimp only [c]
      split
      · omega
      · split <;> omega
    exact ⟨gHi rs+c,gHi rs-c,
      (rectangle rs _ _).mpr
        ⟨gHi rs,c,⟨a.1,Int.le_refl _,best.1,best.2.1⟩,rfl,rfl⟩,best.2.2⟩

/-- Every completion improves simulation strictly while worsening the task. -/
def Tradeoff (rs : List Row) : Prop :=
  ∀ s t : Int, attainable rs s t → 0 < s ∧ t < 0

theorem tradeoff_iff (rs : List Row) :
    Tradeoff rs ↔ 0 < gLo rs + cLo rs ∧ gHi rs - cLo rs < 0 := by
  constructor
  · intro h
    have b := orderedBox rs
    have a : inBox rs (gLo rs) (cLo rs) := by unfold inBox; omega
    have d : inBox rs (gHi rs) (cLo rs) := by unfold inBox; omega
    exact ⟨(h _ _ ((rectangle rs _ _).mpr ⟨_,_,a,rfl,rfl⟩)).1,
           (h _ _ ((rectangle rs _ _).mpr ⟨_,_,d,rfl,rfl⟩)).2⟩
  · intro h s t hst
    obtain ⟨g,c,b,hs,ht⟩ := (rectangle rs s t).mp hst
    unfold inBox at b
    omega

def allCheck (rs : List Row) (k : Int) : Bool :=
  decide (k ≤ gLo rs + cLo rs ∧ k ≤ gLo rs - cHi rs)

def someCheck (rs : List Row) (k : Int) : Bool :=
  decide (k ≤ gHi rs ∧ k ≤ gHi rs - cLo rs ∧ k ≤ gHi rs + cHi rs)

def tradeoffCheck (rs : List Row) : Bool :=
  decide (0 < gLo rs + cLo rs ∧ gHi rs - cLo rs < 0)

theorem allCheck_spec (rs : List Row) (k : Int) :
    allCheck rs k = true ↔ All rs k := by
  simp [allCheck,all_iff]

theorem someCheck_spec (rs : List Row) (k : Int) :
    someCheck rs k = true ↔ SomePair rs k := by
  simp [someCheck,some_iff]

theorem tradeoffCheck_spec (rs : List Row) :
    tradeoffCheck rs = true ↔ Tradeoff rs := by
  simp [tradeoffCheck,tradeoff_iff]

/-- Fully recorded rows have a unique gain pair. -/
theorem recorded (rs : List Row)
    (full : ∀ r ∈ rs, r.old ≠ none ∧ r.new ≠ none) (s t : Int) :
    attainable rs s t ↔ s = gLo rs + cLo rs ∧ t = gLo rs - cLo rs := by
  have eq : gLo rs = gHi rs ∧ cLo rs = cHi rs := by
    induction rs with
    | nil => exact ⟨rfl,rfl⟩
    | cons r rs ih =>
      have tail := ih (fun v h => full v (List.mem_cons_of_mem r h))
      have hr := full r (List.mem_cons_self _ _)
      have same : left r = right r := by
        cases a : r.old <;> cases b : r.new <;> simp [left,right,low,high,a,b] at hr ⊢
      change agree r (left r) + gLo rs = agree r (right r) + gHi rs ∧
        conflict r (left r) + cLo rs = conflict r (right r) + cHi rs
      rw [tail.1,tail.2,same]
      exact ⟨rfl,rfl⟩
  rw [rectangle]
  constructor
  · rintro ⟨g,c,h,hs,ht⟩
    unfold inBox at h
    omega
  · rintro ⟨hs,ht⟩
    exact ⟨gLo rs,cLo rs,by unfold inBox; omega,hs,ht⟩

-- Independently maximizing each gain can give a false impression of feasibility.
-- The first row is a fixed regression on both contracts. The second can give
-- +1 to either contract, but the other then loses one more point.
def obstruction : List Row :=
  [⟨true,true,some true,some false⟩, ⟨true,false,none,none⟩]

example : gHi obstruction + cHi obstruction = 0 := by decide
example : gHi obstruction - cLo obstruction = 0 := by decide
example : ¬ SomePair obstruction 0 := by rw [some_iff]; decide

end MTU.Contracts

/- Executable illustration, outside the proven model. All files are read only.
   Run from the repository root with lean --run paper4/formal/Contracts.lean. -/
open MTU.Contracts

namespace MTU.Data

structure Observation where
  task : Bool
  source : Bool
  old : Bool
  new : Bool
  oldTime : Nat
  newTime : Nat

def labels (v : String) : IO Bool := do
  match v with
  | "A" => return true
  | "R" => return false
  | _ => throw (IO.userError "Invalid binary verdict")

def steps (v : String) : IO Nat := do
  match v.toNat? with
  | some n => return n
  | none => throw (IO.userError "Invalid transition count")

def records (name : String) : IO (List (List String)) := do
  let text ← IO.FS.readFile ("research-audit/course/" ++ name)
  let lines := (text.replace "\r" "").splitOn "\n"
  let rows := lines.tail.filter (fun x => x != "")
  unless rows.length == 511 do throw (IO.userError "Expected 511 records")
  return rows.map (fun x => x.splitOn "\t")

def readBoth : IO (List Observation) := do
  let a ← records "cases.tsv"
  let b ← records "both.tsv"
  let mut result := []
  for (x,y) in a.zip b do
    match x,y with
    | [w,_,t,m,_,_,_,u,_,_,tu], [z,t',m',v,_,tv,_,_,_,_] =>
      unless w == z && t == t' && m == m' do
        throw (IO.userError "Case or reference disagreement")
      let r : Observation := ⟨← labels t, ← labels m, ← labels u, ← labels v,
        ← steps tu, ← steps tv⟩
      result := r :: result
    | _,_ => throw (IO.userError "Unexpected input schema")
  return result.reverse

def view (budget : Nat) (x : Observation) : Row :=
  ⟨x.task, x.source, if x.oldTime ≤ budget then some x.old else none,
    if x.newTime ≤ budget then some x.new else none⟩

def flag (b : Bool) : String := if b then "1" else "0"

def report (rs : List Observation) : IO Unit := do
  let mut cuts : List Nat := []
  let mut largest := 0
  for x in rs do
    largest := max largest (max x.oldTime x.newTime)
    cuts := x.oldTime :: x.newTime :: cuts
  let mut power := 1
  while power < largest do
    cuts := power :: cuts
    power := 2*power
  cuts := power :: cuts
  IO.println "budget\tgLo\tgHi\tcLo\tcHi\tsimLo\tsimHi\ttaskLo\ttaskHi\tall\tsome\ttradeoff"
  for n in cuts.eraseDups.mergeSort (· ≤ ·) do
    let d := rs.map (view n)
    let a := gLo d
    let b := gHi d
    let c := cLo d
    let e := cHi d
    let fields := [toString n,toString a,toString b,toString c,toString e,
      toString (a+c),toString (b+e),toString (a-e),toString (b-c),
      flag (allCheck d 0),flag (someCheck d 0),flag (tradeoffCheck d)]
    IO.println (String.intercalate "\t" fields)

end MTU.Data

def main : IO Unit := do
  MTU.Data.report (← MTU.Data.readBoth)
