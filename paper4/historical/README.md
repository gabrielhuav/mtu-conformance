# Exact language and transition cost of the original encoding in Example 2

The machine and the diagnosis of premature acceptance are prior work. We analyze the specific four-tape XML at [Copstein and Melo, revision 6103b3a](https://github.com/rcopstein/universal-turing-machine/tree/6103b3a7491a002264da34b404dbf1998778c99c), interpreted under the conventions of the [course audit](../../research-audit/curso.md). The initial and accepting control IDs are 0 and 20. The three source instructions and their order are fixed. This extends the [zero-only induction](../../research-audit/course/zeros.md).

## Statement

Let E encode a character 0 as a single zero and a character 1 as two zeros, with one 1 between adjacent codes. Let L be the bit length of E(w). For a nonempty word w this is twice the word length plus its number of ones minus one. The empty word contributes no bits after the fixed 45-bit table and header.

| Form | Verdict | Transition count |
| --- | --- | --- |
| Empty | R | 151 |
| Starts with 1 | R | 154 + 3L |
| 0 | A | 128 |
| k zeros, k ≥ 2 | A | 10k² + 71k + 33 |
| k zeros followed by 1, k ≥ 1 | A | B(k) = 10k² + 95k + 150 |
| k zeros, then 1, then nonempty z, k ≥ 1 | R | B(k) + 109 + (4k+7)(1 + length of E(z)) |

Thus the historical interpreter accepts exactly a nonempty run of zeros followed by an optional one. With final-on-entry semantics the classroom source accepts a nonempty run of zeros followed by a one and any suffix. The task admits only the first one at the very end. For maximum length m ≥ 1 the disagreement counts of the historical run with the task and with the source are m and 2ᵐ−m respectively. A faithful interpreter of the original source gives 2ᵐ−2m task errors. Thus the full replacement reduces task errors for m ≤ 3 and increases them for m ≥ 4. This is a statement about the exhaustive binary domain with equal weight per word.

## Verification argument

At the start of an iteration control 7 scans the first program bit. Tape two contains E(w) up to translation. Its head is at the first bit of the current symbol. Tape three points to the first zero of the current state code with blanks either side of the field. There may be older material strictly beyond the separating blank to its left. Tape four is empty. State codes have one, two and three zeros for q1, q2 and q3 respectively.

[certificate.py](certificate.py) uses the stack model of [zeros.py](../../research-audit/course/zeros.py). The initialization path takes 94 + 3L steps. A first one and an empty word have no applicable source rule, consuming 60 and 57 more transitions respectively before halting in control 12. After at least one zero, q2 handles either next symbol. Rewriting the first one installs the q3 field. If a next symbol exists, the subsequent search consumes 62 steps, again halting in 12. This search does not require reading the unknown tail. There are no transitions out of 12 or 20.

The six successful rewrite paths are below. For a later symbol i ≥ 1 previous zeros have been processed and p = i−1. In a nonfinal iteration r counts the bits of the unprocessed suffix **after its first bit**. The suffix starts with a zero bit for either source symbol.

| Character and context | Last character | Another character follows |
| --- | ---: | ---: |
| First zero | 31 | 54 + 4r |
| Later zero | 58 + 12p | 95 + 12p + 4r |
| First one after zeros | 91 + 12p | 146 + 12p + 4r |

A last character advances to the blank and reaches 20, regardless of the new state code. A nonlast character restores the invariant for the next source position. Ordinary prefix scans preserve earlier zeros in encoded form. The procedure `scan` handles the remaining arbitrary binary string. It checks both XML self-loops, their common head displacements and their effect on each tape. One position is either copied without alteration or erased while other heads scan blanks or stay fixed. Induction on the length of the scanned string transfers it in reverse order between outward-facing stacks, or discards it. The destination blank check in the erasing case prevents treating internal blanks as exterior padding. This is why a symbolic string may cover any sequence of bits, including an empty sequence. The aligned blocks on the left use the earlier power-loop checker.

The invariant and the strictly decreasing unprocessed suffix prove termination. Summing the initialization and applicable paths gives the counts in the first table. In particular, adding a nonempty tail to a word ending at the first one adds 3 transitions per extra bit at initialization and 4 per preceding zero. The one costs 55 + 4r more, followed by 62 steps for the failed search. Writing the extra bit count as r+2 gives the final formula above.

Run `python -B paper4/historical/certificate.py` from a checkout. Alternatively, supply `--original PATH` with the pinned XML, SHA-256 `57107174a4d707b9e9729f29b2f48e101637eb3a39861358d9e7e61e1f1ac89b`. The check covers the ten symbolic paths, then compares both counts and decisions with a concrete XML interpreter on all 2,047 words through length ten and with the 511 archived JFLAP runs. The Python checker, parsing, symbolic induction and cost summation remain outside the Lean development.
