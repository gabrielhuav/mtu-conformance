import Std

/- Modelo de las fronteras. El argumento de que cada tramo de micropasos del
   XML refina esta búsqueda se desarrolla aparte, en demostracion.tex.
   No se importa un conjunto finito de ejecuciones para la inducción. -/
namespace MTU

inductive Dir where
  | left | stay | right
deriving DecidableEq

def offset : Dir → Int
  | .left => -1
  | .stay => 0
  | .right => 1

structure Action (Q A : Type) where
  symbol : A
  dir : Dir
  target : Q

structure Row (Q A : Type) where
  src : Q
  readSym : A
  action : Action Q A

structure Cfg (Q A : Type) where
  pc : Q
  tape : Int → A
  head : Int
  log : List Dir

variable {Q A : Type} [DecidableEq Q] [DecidableEq A]

def lookup (q : Q) (a : A) : List (Row Q A) → Option (Action Q A)
  | [] => none
  | r :: rs =>
    if r.src = q ∧ r.readSym = a then some r.action else lookup q a rs

def applyAction (c : Cfg Q A) (r : Action Q A) : Cfg Q A :=
  ⟨r.target, fun i => if i = c.head then r.symbol else c.tape i,
   c.head + offset r.dir, c.log ++ [r.dir]⟩

def step (final : Q → Bool) (rules : List (Row Q A)) (c : Cfg Q A) :
    Option (Cfg Q A) :=
  if final c.pc then none
  else (lookup c.pc (c.tape c.head) rules).map (applyAction c)

def run (final : Q → Bool) (rules : List (Row Q A)) (start : Cfg Q A) :
    Nat → Option (Cfg Q A)
  | 0 => some start
  | n+1 => (run final rules start n).bind (step final rules)

-- La clave de búsqueda del intérprete solo contiene los bits del estado.
abbrev Bits := List Bool
abbrev Tagged := Bits × Bool

variable (code : Q → Bits) (final : Q → Bool)

def tag (q : Q) : Tagged := (code q, final q)

def encodeAction (a : Action Q A) : Action Tagged A :=
  ⟨a.symbol, a.dir, tag code final a.target⟩

def encodeRow (r : Row Q A) : Row Tagged A :=
  ⟨tag code final r.src, r.readSym, encodeAction code final r.action⟩

def pack (c : Cfg Q A) : Cfg Tagged A :=
  ⟨tag code final c.pc, c.tape, c.head, c.log⟩

def scan (key : Bits) (a : A) : List (Row Tagged A) → Option (Action Tagged A)
  | [] => none
  | r :: rs =>
    if r.src.1 = key ∧ r.readSym = a then some r.action else scan key a rs

def macroStep (table : List (Row Tagged A)) (c : Cfg Tagged A) :
    Option (Cfg Tagged A) :=
  if c.pc.2 then none
  else (scan c.pc.1 (c.tape c.head) table).map fun a =>
    ⟨a.target, fun i => if i = c.head then a.symbol else c.tape i,
     c.head + offset a.dir, c.log ++ [a.dir]⟩

def interpret (table : List (Row Tagged A)) (start : Cfg Tagged A) :
    Nat → Option (Cfg Tagged A)
  | 0 => some start
  | n+1 => (interpret table start n).bind (macroStep table)

variable (inj : ∀ x y, code x = code y → x = y)
include inj

theorem scan_correct (q : Q) (a : A) (rs : List (Row Q A)) :
    scan (code q) a (rs.map (encodeRow code final)) =
      (lookup q a rs).map (encodeAction code final) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    have same : code r.src = code q ↔ r.src = q :=
      ⟨inj _ _, congrArg code⟩
    simp only [List.map_cons, scan, encodeRow, tag, lookup, same]
    split
    · rfl
    · exact ih

theorem step_correct (rs : List (Row Q A)) (c : Cfg Q A) :
    macroStep (rs.map (encodeRow code final)) (pack code final c) =
    (step final rs c).map (pack code final) := by
  simp only [macroStep, pack, tag, step, scan_correct code final inj]
  cases final c.pc
  · cases lookup c.pc (c.tape c.head) rs <;> rfl
  · rfl

theorem prefix_correct (rs : List (Row Q A)) (c : Cfg Q A) (n : Nat) :
    interpret (rs.map (encodeRow code final)) (pack code final c) n =
      (run final rs c n).map (pack code final) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [interpret, run, ih]
    cases run final rs c n with
    | none => rfl
    | some d => exact step_correct code final inj rs d

-- none = se puede continuar, some true = acepta, some false = para sin aceptar.
def verdict (rs : List (Row Q A)) (c : Cfg Q A) : Option Bool :=
  if (step final rs c).isSome then none else some (final c.pc)

def observed (table : List (Row Tagged A)) (c : Cfg Tagged A) : Option Bool :=
  if (macroStep table c).isSome then none else some c.pc.2

theorem stop_correct (rs : List (Row Q A)) (c : Cfg Q A) :
    observed (rs.map (encodeRow code final)) (pack code final c) =
      verdict final rs c := by
  rw [observed, verdict, step_correct code final inj]
  cases step final rs c <;> rfl

theorem verdict_all_prefixes (rs : List (Row Q A)) (c : Cfg Q A) (n : Nat) :
    (interpret (rs.map (encodeRow code final)) (pack code final c) n).bind
      (observed (rs.map (encodeRow code final))) =
    (run final rs c n).bind (verdict final rs) := by
  rw [prefix_correct code final inj]
  cases run final rs c n with
  | none => rfl
  | some d => exact stop_correct code final inj rs d

theorem infinite_iff (rs : List (Row Q A)) (c : Cfg Q A) :
    (∀ n, (interpret (rs.map (encodeRow code final)) (pack code final c) n).isSome = true) ↔
    (∀ n, (run final rs c n).isSome = true) := by
  simp only [prefix_correct code final inj]
  constructor <;> intro h n <;> specialize h n <;>
    cases e : run final rs c n <;> rw [e] at h <;> exact h

#print axioms MTU.prefix_correct
#print axioms MTU.verdict_all_prefixes
#print axioms MTU.infinite_iff
end MTU
