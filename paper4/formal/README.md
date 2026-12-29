# Two binary contracts with partially observed verdicts

Both [Contracts.lean](Contracts.lean) and [Minimum.lean](Minimum.lean) use Lean 4.12.0 and its standard library. All theorems are in `MTU.Contracts`. A list has one row per test, with two known references and two potentially missing verdicts. The result concerns that fixed list.

## Reproduce from the root of the repository

```sh
python -B paper4/formal/check.py
```

Use `--lean PATH` if the executable is outside PATH. The script compiles in a temporary directory, checks axiom dependencies for 13 declarations and compares 147 thresholds with [budget.csv](../budget.csv). Only Lean's standard axioms `propext`, `Classical.choice` and `Quot.sound` appear. Neither Mathlib nor network access is needed. The Python check was run with CPython 3.12.

To print the tab-separated observations separately, run

```sh
lean --run paper4/formal/Contracts.lean
```

The driver reads [cases.tsv](../../research-audit/course/cases.tsv) and [both.tsv](../../research-audit/course/both.tsv). It checks the 511 paired identifiers and their common references. It reveals a decision exactly when its recorded transition count is at most the budget. The budget grid contains every distinct recorded completion count and the powers of two through 2,048. The columns `all` and `some` use the weak margin 0. A value of 1 in `some` includes the case when every completion qualifies. The CSV's categorical label `some` instead excludes `all`. The comparison accounts for this difference.

## Exact joint region

In one row, T is the task reference, M the direct source verdict and U and V the baseline and candidate verdicts. Both references are binary. An observed cell in U or V must retain its value. A missing cell may take either binary value independently. Let S be the decrease in disagreements against M and H the decrease against T. A positive number means fewer candidate errors. The recursive predicate `attainable rows S H` assigns a legal U and V at each row, subtracts their gains and requires both residuals to reach zero together.

For each verdict cell use the interval [0,0] on agreement with M, [1,1] on disagreement and [0,1] if missing. The row's source gain ranges from the lower baseline error minus the upper candidate error to the upper baseline error minus the lower candidate error. Add the row intervals separately on the agreement stratum T = M and the conflict stratum T ≠ M. Denote the two integer ranges by [Glo,Ghi] and [Clo,Chi].

* `opposite` proves that a conflict row reverses the sign of the gain. This step uses binary verdicts.
* `rectangle` proves an equivalence. A pair (S,H) is attainable exactly when integers g and c lie in the respective intervals and satisfy S = g + c and H = g − c. The reverse direction constructs witnesses by splitting integer intervals one row at a time. Independent marginal bounds would lose the coupling.
* `parity` gives even S + H and S − H. `recorded` proves uniqueness for fully recorded rows. There, simultaneous strict improvement requires and suffices that g > |c|.
* `all_iff` states that every completion satisfies S ≥ k and H ≥ k exactly when Glo + Clo ≥ k and Glo − Chi ≥ k.
* `some_iff` states that at least one completion satisfies both inequalities exactly when Ghi ≥ k, Ghi − Clo ≥ k and Ghi + Chi ≥ k. Here the best conflict contribution is the integer nearest zero in its interval.
* `tradeoff_iff` states that every completion has S > 0 and H < 0 exactly when Glo + Clo > 0 and Ghi − Clo < 0. The three decision functions have corresponding `_spec` theorems.

The two-row `obstruction` example has upper bounds S = 0 and H = 0 separately. No completion achieves both. With all classroom verdicts known, G = 8 and C = 240 give S = 248 and H = −232. At budget 452 the observed interval for S is [16,253] and the interval for H is [−238,−1]. This is the first threshold where the joint direction is forced.

## A smallest set of revealed verdicts

For a nonnegative integer k require S ≥ k and H ≤ −k on every completion. Fix the N references and row identities throughout. With both columns hidden, the two separate lower bounds for S and −H are each −N. The corresponding worst completions can differ.

| Cell revealed | Adds one to the lower bound on S when | Adds one to the lower bound on −H when |
| --- | --- | --- |
| Baseline U | U differs from M | U agrees with T |
| Candidate V | V agrees with M | V differs from T |

A visible cell contributes to both bounds, only the first, only the second or neither. A missing cell produces no credit. Write s, a and b for the numbers of visible cells in the first three categories, and D = N + k.

* `lowerBounds` and `forced_iff` establish the link to the joint region. A sufficient set exists exactly when s + a ≥ D and s + b ≥ D.
* `minimum` constructs a sufficient sublist containing q = min(D,s) shared credits and D − q credits of each exclusive type. Every sufficient sublist has length at least 2D − q.
* `Disclosure` permits only hiding previously visible cells. `realize` constructs such a disclosure for every sublist of credits. `disclosure_sub` proves the converse and preserves the number of rows.
* `minimumDisclosure` therefore proves achievability and minimality for the actual recorded cells in the model. Neither reference may be hidden, altered or dropped.

For the classroom data k = 1 and D = 512. At budget 452, s = 254 gives a minimum of 770 displayed verdicts. At full disclosure s = 480 gives 544. The [witness generator](../witness.py) and [cell records](../witness.csv) implement these examples separately.

## What the proofs do and do not cover

The results hold for any finite list satisfying the stated reference and completion semantics. The executable file reader, the empirical records, the budget experiment and the implementation of the interpreters are outside the formal proof. Free pointwise completions can be conservative if outputs are linked by a common machine, program invariants or repeated input identities. A missing decision is a hypothetical binary completion here. The calculation does not guarantee termination or assign a verdict to a genuine stall.

The minimum counts individual revealed verdicts when the available pool is known. It does not optimize execution order, physical cost, bytes stored or the number of complete pairs. T and M remain fixed. Changing the source table changes M and requires a separate comparison.

The [earlier cost model](../../proof/cost_general/README.md) treats a different question under explicit hypotheses about search, selected actions and phase prices. It can be checked separately with `lean proof/cost_general/Cost.lean`. None of those assumptions are needed for the verdict-count theorems.
