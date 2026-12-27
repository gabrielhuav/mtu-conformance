import Std

/- Geometry and tape semantics of fixed-width blocks on a two-sided tape.
   The codebook is a parameter. All indices of logical cells are integers.
   No parser, transition generator, or particular runtime is assumed here. -/
namespace MTU.Blocks

structure Width where
  n : Nat
  pos : 0 < n

abbrev Tape (α : Type) := Int → α
abbrev Block (w : Width) (β : Type) := Fin w.n → β

variable {α β : Type} (w : Width)

def start (j : Int) : Int := j * (w.n : Int)
def addr (j : Int) (i : Fin w.n) : Int := start w j + i.val
def owner (x : Int) : Int := x / (w.n : Int)

theorem widthPositive : 0 < (w.n : Int) := by
  have := w.pos
  omega

def offset (x : Int) : Fin w.n :=
  ⟨(x % (w.n : Int)).toNat, by
    have h := widthPositive w
    have lo := Int.emod_nonneg x (show (w.n : Int) ≠ 0 by omega)
    have represented := Int.toNat_of_nonneg lo
    have := Int.emod_lt_of_pos x h
    omega⟩

theorem divmod (j r : Int) (lo : 0 ≤ r) (hi : r < (w.n : Int)) :
    owner w (start w j + r) = j ∧ (start w j + r) % (w.n : Int) = r := by
  apply (Int.ediv_emod_unique (widthPositive w)).mpr
  exact ⟨by unfold start; rw [Int.mul_comm (w.n : Int) j, Int.add_comm], lo, hi⟩

@[simp] theorem owner_addr (j : Int) (i : Fin w.n) : owner w (addr w j i) = j :=
  (divmod w j i.val (by omega) (by omega)).1

@[simp] theorem offset_addr (j : Int) (i : Fin w.n) : offset w (addr w j i) = i := by
  apply Fin.ext
  change ((start w j + (i.val : Int)) % (w.n : Int)).toNat = i.val
  rw [(divmod w j i.val (by omega) (by omega)).2]
  rfl

@[simp] theorem reconstruct (x : Int) : addr w (owner w x) (offset w x) = x := by
  have nz : (w.n : Int) ≠ 0 := by have := widthPositive w; omega
  change x / (w.n : Int) * (w.n : Int) + ↑(x % (w.n : Int)).toNat = x
  rw [Int.toNat_of_nonneg (Int.emod_nonneg x nz), Int.mul_comm]
  exact Int.ediv_add_emod x w.n

theorem boundary (h : Int) :
    owner w (start w h) = h ∧ start w h % (w.n : Int) = 0 := by
  simpa using divmod w h 0 (by omega) (widthPositive w)

-- In particular, h may be negative and w.n may be one.
theorem deadBoundary (h : Int) :
    owner w (start w h + w.n - 1) = h ∧
    (start w h + w.n - 1) % (w.n : Int) = (w.n : Int) - 1 := by
  have := widthPositive w
  rw [Int.add_sub_assoc]
  exact divmod w h ((w.n : Int) - 1) (by omega) (by omega)

theorem shift (h d : Int) :
    start w h + d * (w.n : Int) = start w (h + d) :=
  (Int.add_mul h d (w.n : Int)).symm

def put (t : Tape α) (h : Int) (a : α) : Tape α :=
  fun x => if x = h then a else t x

def encode (code : α → Block w β) (t : Tape α) : Tape β :=
  fun x => code (t (owner w x)) (offset w x)

def readBlock (u : Tape β) (h : Int) : Block w β := fun i => u (addr w h i)

@[simp] theorem read_encode (code : α → Block w β) (t : Tape α) (h : Int) :
    readBlock w (encode w code t) h = code (t h) := by
  funext i
  simp [readBlock, encode]

theorem encode_injective (code : α → Block w β)
    (inj : ∀ a b, code a = code b → a = b) (t u : Tape α)
    (eq : encode w code t = encode w code u) : t = u := by
  funext h
  apply inj
  rw [← read_encode w code t h, ← read_encode w code u h, eq]

theorem blank_tape (code : α → Block w β) (blank : α) (empty : β)
    (hc : code blank = fun _ => empty) :
    encode w code (fun _ => blank) = fun _ => empty := by
  funext x
  simp [encode, hc]

-- The last w.n - k cells of block h have been rewritten.
def suffix (u : Tape β) (h : Int) (v : Block w β) (k : Nat) : Tape β :=
  fun x => if owner w x = h ∧ k ≤ (offset w x).val then v (offset w x) else u x

theorem suffix_empty (u : Tape β) (h : Int) (v : Block w β) :
    suffix w u h v w.n = u := by
  funext x
  have hi := (offset w x).isLt
  simp [suffix, Nat.not_le_of_gt hi]

-- The guard on a write transition still sees the old symbol.
theorem before_write (code : α → Block w β) (t : Tape α) (h : Int)
    (v : Block w β) (i : Fin w.n) :
    suffix w (encode w code t) h v (i.val + 1) (addr w h i) = code (t h) i := by
  simp [suffix, encode, show ¬ i.val + 1 ≤ i.val by omega]

theorem replace_block (code : α → Block w β) (t : Tape α) (h : Int) (a : α) :
    suffix w (encode w code t) h (code a) 0 = encode w code (put t h a) := by
  funext x
  by_cases e : owner w x = h <;> simp [suffix, encode, put, e]

theorem suffix_succ (u : Tape β) (h : Int) (v : Block w β) (i : Fin w.n) :
    put (suffix w u h v (i.val + 1)) (addr w h i) (v i) =
      suffix w u h v i.val := by
  funext x
  by_cases atCell : x = addr w h i
  · subst x
    simp [put, suffix]
  · have next : (owner w x = h ∧ i.val + 1 ≤ (offset w x).val) ↔
          (owner w x = h ∧ i.val ≤ (offset w x).val) := by
      constructor
      · rintro ⟨e,hlt⟩
        exact ⟨e, by omega⟩
      · rintro ⟨e,hle⟩
        have diff : (offset w x).val ≠ i.val := by
          intro same
          apply atCell
          have ho : offset w x = i := Fin.ext same
          exact (reconstruct w x).symm.trans (by rw [e, ho])
        exact ⟨e, by omega⟩
    simp only [put, if_neg atCell, suffix, next]

-- Execute a descending sequence of point writes, starting at position k-1.
def sweep (h : Int) (v : Block w β) : (k : Nat) → k ≤ w.n → Tape β → Tape β
  | 0, _, u => u
  | k+1, bound, u =>
    let i : Fin w.n := ⟨k, bound⟩
    sweep h v k (by omega) (put u (addr w h i) (v i))

theorem sweep_suffix (u : Tape β) (h : Int) (v : Block w β) (k : Nat) (bound : k ≤ w.n) :
    sweep w h v k bound (suffix w u h v k) = suffix w u h v 0 := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [sweep]
    have single := suffix_succ w u h v ⟨k, bound⟩
    simp only [single]
    exact ih _

theorem sweep_encode (code : α → Block w β) (t : Tape α) (h : Int) (a : α) :
    sweep w h (code a) w.n (Nat.le_refl _) (encode w code t) =
      encode w code (put t h a) := by
  have hs := sweep_suffix w (encode w code t) h (code a) w.n (Nat.le_refl _)
  rw [suffix_empty, replace_block] at hs
  exact hs

/- Displacement lists for the physical paths through the block compiler.
   Each entry counts as one physical transition, including a stationary one.
   Only the directions -1, 0, 1 are used by the machine. The arithmetic
   identities below are valid for arbitrary integer displacements. -/

def walk (x : Int) : List Int → Int
  | [] => x
  | d :: rest => walk (x + d) rest

theorem walk_append (x : Int) (a b : List Int) :
    walk x (a ++ b) = walk (walk x a) b := by
  induction a generalizing x with
  | nil => rfl
  | cons d _ ih => exact ih (x + d)

theorem walk_repeat (x d : Int) (k : Nat) :
    walk x (List.replicate k d) = x + d * (k : Int) := by
  induction k generalizing x with
  | zero => simp [walk]
  | succ k ih =>
    rw [List.replicate_succ, walk, ih, Int.ofNat_succ, Int.mul_add, Int.mul_one]
    omega

def scan (d : Int) := List.replicate (w.n - 1) d ++ [0]

def relocate (d : Int) : List Int :=
  if d = 0 then [] else List.replicate w.n d

def path (d : Int) := scan w 1 ++ scan w (-1) ++ relocate w d

theorem read_position (h : Int) (i : Fin w.n) :
    walk (start w h) (List.replicate i.val 1) = addr w h i := by
  rw [walk_repeat, Int.one_mul]
  rfl

theorem write_position (h : Int) (i : Fin w.n) :
    walk (start w h + w.n - 1) (List.replicate (w.n - 1 - i.val) (-1)) =
      addr w h i := by
  rw [walk_repeat, Int.neg_mul, Int.one_mul]
  unfold addr
  omega

theorem scan_cost (d : Int) : (scan w d).length = w.n := by
  have := w.pos
  simp [scan]
  omega

theorem read_end (h : Int) :
    walk (start w h) (scan w 1) = start w h + w.n - 1 := by
  have := w.pos
  rw [scan, walk_append, walk_repeat, Int.one_mul, walk, walk]
  omega

theorem write_end (h : Int) :
    walk (start w h + w.n - 1) (scan w (-1)) = start w h := by
  have := w.pos
  rw [scan, walk_append, walk_repeat, Int.neg_mul, Int.one_mul, walk, walk]
  omega

theorem path_end (h d : Int) :
    walk (start w h) (path w d) = start w (h + d) := by
  rw [path, walk_append, walk_append, read_end, write_end, relocate]
  by_cases hd : d = 0
  · simp [hd, walk]
  · rw [if_neg hd, walk_repeat, shift]

theorem path_cost (d : Int) :
    (path w d).length = if d = 0 then 2 * w.n else 3 * w.n := by
  rw [path, List.length_append, List.length_append, scan_cost, scan_cost, relocate]
  by_cases hd : d = 0 <;> simp [hd] <;> omega

theorem missing_rule (h : Int) :
    (scan w 1).length = w.n ∧
    owner w (walk (start w h) (scan w 1)) = h ∧
    walk (start w h) (scan w 1) % (w.n : Int) = (w.n : Int) - 1 := by
  rw [read_end]
  exact ⟨scan_cost w 1, deadBoundary w h⟩

theorem block_step (code : α → Block w β) (t : Tape α) (h d : Int) (a : α) :
    readBlock w (encode w code t) h = code (t h) ∧
    sweep w h (code a) w.n (Nat.le_refl _) (encode w code t) =
      encode w code (put t h a) ∧
    walk (start w h) (path w d) = start w (h + d) ∧
    (path w d).length = (if d = 0 then 2 * w.n else 3 * w.n) :=
  ⟨read_encode w code t h, sweep_encode w code t h a, path_end w h d, path_cost w d⟩

#print axioms MTU.Blocks.block_step
#print axioms MTU.Blocks.missing_rule
#print axioms MTU.Blocks.encode_injective
end MTU.Blocks
