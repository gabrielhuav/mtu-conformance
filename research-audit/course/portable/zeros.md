# Why every nonempty string of zeros is accepted

**Proposition.** For each integer n ≥ 1, the historical four-tape table reaches its accepting state 20 on the encoding of Example 2 and the input 0ⁿ. The reconstructed one-tape source halts in nonfinal q2 after n source steps. The advertised language also excludes the word.

The proposition concerns the exact [XML identified in the supplement](../../README.md), with empty blocks treated as states, unbounded two-way tapes, the first head on the first encoded symbol and the remaining tapes blank. A tilde in a read field matches any symbol. A tilde in a write field preserves the symbol. The interpreter uses internal stationary moves. The three source rules all move right.

The prior published diagnosis of the right-edge transition is credited in the [supplement](../../README.md). The argument below establishes a family of witnesses and a cost formula for this particular table.

## Invariant

Write Dₙ = 0(10)ⁿ⁻¹ for the encoded input. The 45-bit prefix P includes the three rules and the triple separator. Numbers below refer to XML state IDs. At the start of an iteration after i zeros, 0 ≤ i < n, control is at 7 and the following properties hold.

1. Tape 1 contains P Dₙ and points to the first bit. This distinguishes this boundary from other visits to state 7.
2. Tape 2 has one nonblank interval Dₙ. The current zero is at offset 2i from its present left edge. The physical interval can move.
3. For i = 0, tape 3 contains only one zero and points to it. For i > 0, its head is on the first of two consecutive zeros. The cell immediately to their left and all cells beyond their right end are blank. Older symbols farther left are permitted.
4. Tape 4 is blank. Its absolute head position is immaterial.

**Base.** States 0, 1 and 3 scan P. State 4 copies Dₙ to tape 2. State 2 rewinds the two tapes. States 5 and 6 set up tape 3 and enter state 7. The `initialize` path in [zeros.py](zeros.py) checks this phase with v = n − 1.

**Step.** For i = 0 the active state field selects the first source rule. For i > 0 the first rule fails the state test and the second is selected. Both read and preserve zero, enter q2 and move right. The interpreter marks the current symbol's boundaries and rebuilds the data interval through tape 4. States 31 and 32 update the simulated state field. Upon entry to 18, the checker requires tape 2 to have its original data and relative head position and tape 4 to be blank again.

State 18 traverses the current zero. If a separator follows, the head advances to the next zero. The search returns to the start of P. The blank preceding the new active state field bounds the rewind on tape 3. The invariant holds with i increased by one. If no separator follows, the head reads a blank on tape 2. The sole transition to the accepting state, 18 → 20, tests that blank and ignores the other three tapes. The execution accepts. Each finite scan completes and each iteration handles one more zero.

The ordinary source reaches q2 on the first zero and takes its q2 loop n − 1 times. The next symbol is blank and there is no enabled transition. Since q2 is nonfinal, the source halts without accepting. This proves the discrepancy for every positive n.

## Interpreter transitions

When a previous zero exists, put p = i − 1. When a following zero exists, put r = n − i − 2. Every exponent in its applicable case is nonnegative. Zero repetitions are allowed.

| Phase | Path count from XML | Count after substitution |
|---|---:|---:|
| Setup | 97 + 6v | 6n + 91 |
| Only iteration for n = 1 | 31 | 31 |
| First for n ≥ 2 | 54 + 8r | 8n + 38 |
| Interior, 1 ≤ i ≤ n − 2 | 95 + 12p + 8r | 8n + 4i + 67 |
| Last for n ≥ 2 | 58 + 12p | 12n + 34 |

For n = 1 the count is 97 + 31 = **128**. For n ≥ 2 the interior index sum is (n − 2)(n − 1)/2, giving

```text
(6n + 91) + (8n + 38) + (n − 2)(8n + 67) + 2(n − 2)(n − 1) + (12n + 34)
= 10n² + 71n + 33.
```

For example, the count at n = 4 is 477. The [JFLAP table](cases.tsv) contains the first eight positive lengths.

## Scope of the certificate

[zeros.py](zeros.py) reads the pinned XML. Transition numbers in its paths are one-based XML ordinals. State IDs retain their original values. The checker verifies that guards for transitions from the same state are disjoint.

Each tape is represented by two sequences starting nearest the cursor. A pair of a word and a variable denotes that word raised to a free nonnegative integer power. Each loop returns to its initial control. On each tape every transition in a loop either moves in one common direction or leaves the cell unchanged and stationary. The checker verifies the input block and the output block. By induction on the exponent, a loop consumes the entire repeated input block, pushing the written block in reverse order onto the opposite stack. Reorienting explicit symbols uses (ab)ᵏa = a(ba)ᵏ. An opaque tail cannot be read.

The path checks cover initialization and the four combinations of first and last. A separate concrete XML evaluator in [check.py](check.py) checks the physical counts for n = 1 through 28. The proof combines written induction with symbolic checks in Python. It assumes the checker and the stated XML interpretation are sound. It does not verify the Java engine or establish an unrestricted language characterization for other inputs.
