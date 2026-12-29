# When a more faithful interpreter makes more task errors

*A worked example for the course project. The counting argument applies to binary verdicts. The measurements below describe a single teaching example.*

A student runs the string `0101` through a recognizer whose stated task is to accept one or more zeros followed by a single final one. It rejects. The task test passes. But the source machine enters a final state immediately after `01`. Under the course convention, a faithful interpreter must accept that program on that input, with two unread symbols.

## Measure two contracts on the same inputs

Let **T** be the task predicate, **M** the direct source verdict and **U** the verdict on the encoded input. Fix the same set of inputs for all three. First record missing decisions separately. The following identity requires a binary verdict from all three on every retained input.

Group the inputs by which verdict stands alone.

| Verdict pattern | Meaning | Count | Classroom example |
| --- | --- | ---: | --- |
| T = M ≠ U | Interpreter disagrees with both | b | `0` |
| T = U ≠ M | Task check conceals a simulation disagreement | c | `0101` |
| M = U ≠ T | Faithful simulation inherits a source error | h | `0101` with the new interpreter |
| T = M = U | Both checks pass | a | `0001` |

Write d(X,Y) for the number of disagreements on the retained inputs. Since only two verdicts are possible, the four rows exhaust the cases. Counting the unequal columns gives

$$
d(T,M)=c+h,\qquad d(M,U)=b+c,\qquad d(T,U)=b+h.
$$

Replacing U by any interpreter U′ agreeing with M throughout this set changes the number of task errors by

$$
d(T,U')-d(T,U)=(c+h)-(b+h)=c-b.
$$

Hence improving simulation to exact agreement **increases task errors precisely when c exceeds b**. This is elementary disagreement accounting. It needs no assumption of independent tests or random sampling. If a third verdict such as timeout is allowed, all three outputs can differ and this partition needs another row. Comparing different sets of terminated inputs can invalidate the subtraction.

## One source, two interpreters, then one source edit

We use Example 2 of [Copstein and Melo](https://github.com/rcopstein/universal-turing-machine/tree/6103b3a7491a002264da34b404dbf1998778c99c) as reconstructed in the Theory of Computation course at ESCOM, IPN. The stated task is T = 0⁺1. The [three source rules](../examples/slide225.json) enter a designated final state on the first one following a nonempty run of zeros. This convention gives M the language 0⁺1{0,1}*. The historical input format does not separately transmit a set of accepting states. The convention matters when interpreting a discrepancy.

We retain every binary string of length zero through eight. The blank input contributes only one unanimous rejection. Each verdict below was recorded for the same 511 strings. The historical control uses the original transition table with a compatibility adjustment for loading. The new interpreter is an independent four-tape design with an explicit acceptance convention. Its rule table is fixed across the last two rows.

| Interpreter and program | d(T,M) | d(M,U) | d(T,U) | b | c | h | a |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical, classroom table | 240 | 248 | 8 | 8 | 240 | 0 | 263 |
| Prototype, classroom table | 240 | 0 | 240 | 0 | 0 | 240 | 271 |
| Prototype, blank-check table | 0 | 0 | 0 | 0 | 0 | 0 | 511 |

For the original source, 240 disagreements become visible to the task test when simulation improves, while eight disappear. The net change is **232 additional task errors**, even though all 248 simulation disagreements disappear. This comparison changes the implementation and encoding. It does not identify a single causal transition. In the last comparison we vary only the source table. The first one leads to a nonfinal test state. The extra rule accepts only on a blank. With this table the same interpreter satisfies both checks on all 511 words.

For a maximum word length m ≥ 1 the original table accepts every string beginning with zero except strings consisting entirely of zeros. There are 2ᵐ − 1 − m such words and m − 1 target words. The resulting task discrepancy for any faithful simulation is **2ᵐ − 2m**. This generalizes the 240 count for the source convention. It says nothing about an arbitrary historical interpreter outside the measured domain.

For the other direction a [separate induction](course/zeros.md) establishes that this historical transition table accepts every 0ⁿ for n ≥ 1. Its physical cost is 128 transitions for n = 1 and 10n² + 71n + 33 for n ≥ 2 under the specified XML semantics. This rules out an isolated counterexample. A [prior report by Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) already describes the right-end acceptance issue and the need for an explicit final-state convention. We use it as prior work.

## Check the counts

Run `python -I -S -B research-audit/contrast.py` from the repository root. The [script](contrast.py) checks word coverage, the two shared columns and all three disagreement identities against the [historical](course/cases.tsv) and [paired prototype](course/both.tsv) records. The [machine-readable result](contrast.csv) includes the full partition. For execution details see the [course audit](curso.md) and the [source control](course/both.md).

This example uses verdicts and source step counts. It does not validate arbitrary hidden states, prove that intermediate testing is generally superior, or measure how common compensating errors are. The synthetic mutation study is a separate experiment with different units and inclusion rules.
