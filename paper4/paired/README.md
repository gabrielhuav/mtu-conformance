# One classroom intervention in four interpreters

What changes when a source program must check the blank following its first one? This is an exhaustive comparison on the 511 binary strings of length zero through eight. There are two source programs and four interpreters. All eight cells of this design use the same inputs. Each cell has 511 interpreted runs. No run was truncated or dropped.

## Paired observations

The three-rule teaching program (`slide`) enters a designated final state upon reading its first one after a nonempty prefix of zeros. The four-rule program (`exact`) makes this target nonfinal and accepts only by taking a leftward transition on blank to a new final state. Both programs come from [comparison/compare.py](../../comparison/compare.py). The task predicate is membership in 0⁺1. An absent rule outside a final state rejects. The empty input is included by convention.

| Source | Accepts | Task disagreements | Source actions | Logical observations per interpreter | Discrepant observations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three rules | 247 | 240 | 749 | 1,260 | 0 |
| Blank check | 7 | 0 | 756 | 1,267 | 0 |

The results above hold separately in all four interpreters. The 1,022 source/input pairs were executed directly as one-tape JFFs and also evaluated by a sparse-tape Python reference. Both agreed on every verdict and action count. The 4,088 interpreted runs reproduced those verdicts and counts. At all 10,108 source observations, the decoded state, head and map of nonblank cells agreed with the Python reference. The exit configuration of each interpreted run was checked separately, including cases in which the exit was itself the final action boundary. Rejection for a missing rule does not add a source action.

The historical implementation of Copstein and Melo uses a different convention for accepting states. Its [separate historical run](../../research-audit/curso.md) establishes the motivating discrepancy. It is **not** one of these four interpreters. The four models are distinct artifacts tested with the same JFLAP runtime and the same two program encodings at the logical level. These observations do not estimate a population error rate.

## Physical transitions

| Interpreter | Tapes | Three rules | Blank check | Difference |
| --- | ---: | ---: | ---: | ---: |
| Prototype (`trace`) | 4 | 53,436 | 76,855 | 23,419 |
| Rico Espluga (`rico`) | 4 | 219,373 | 279,713 | 60,340 |
| CS 154 (`cs154`) | 1 | 1,738,421 | 2,198,488 | 460,067 |
| Rodger and Finley (`book`) | 3 | 91,284 | 123,508 | 32,224 |

These are counts of physical transitions up to the specific observer's stopping condition. In particular, the three-tape model starts with three prepared inputs. A reported difference is within one implementation under a source intervention, which also changes the table size and the encoded states. These measurements neither isolate an architectural effect nor determine wall-clock performance.

### Why the prototype incurs exactly three possible increments

This analysis followed inspection of the observations. The [Lean model](Repair.lean) imports the [executable cost semantics](../../proof/cost_general/Cost.lean). For the two ordered tables and any binary word, theorem `MTU.Repair.repairCost` gives an additive difference on the run cost at fuel |w| + 2 from the same initial configuration with state index zero and word w at the head, followed by blank. This fuel suffices because the programs move right through a prefix of zeros and take at most one further action after reading one. The two-bit state width makes each record ten symbols long. The common physical initialization of 2|w| + 9 cancels.

* **Both reject, +11.** If the word lacks a leading run of zeros immediately followed by one, both programs end in state 0 or 1 after a failed search. The extra row for state 2 differs in the first bit. Discarding it costs 10 + 1.
* **Accept then reject, +83.** If a suffix remains after that first one, the changed third row continues for 52 instead of accepting for 16. The new search skips three rows at 11 each, skips the last on a symbol mismatch at 13, then rejects for one more transition. The increment is 36 + 47.
* **Both accept, +85.** With no remaining suffix, the search skips the first three rows at 11 each and takes the fourth row to acceptance at 16. The increment is 36 + 49. This is the only class that adds a source action.

These classes have 264, 240 and 7 members. Their contributions sum to 264 × 11 + 240 × 83 + 7 × 85 = 23,419. The checker also predicts the physical counts at every recorded prototype boundary and exit using [proof/cost.py](../../proof/cost.py). The theorem is about the named tables, order, state coding, and phase-price model. The model does not verify the JFLAP parser, XML execution or measurement tooling. The [other implementations](differences.tsv) have different physical cost profiles.

## Evidence and controls

* [runs.tsv](runs.tsv) gives the task, direct and interpreted verdicts, source action and boundary counts, sum of the lengths of the supplied input tapes and physical times at the first boundary, last boundary and exit. The empty word is written as `lambda`.
* [views.tsv](views.tsv) gives every decoded source boundary. Cells are `index:symbol` pairs in source coordinates. A dash indicates an entirely blank tape. Only derived observations are retained. Rerun the physical experiment to audit decoding.
* [summary.tsv](summary.tsv) decomposes transitions into those before the first boundary, between the first and last, and after the last. [differences.tsv](differences.tsv) compares costs within each interpreter for the three verdict pairs in original/revised order.
* [calibration.tsv](calibration.tsv) records four additional sensitivity checks, excluded from the study totals. Input `01` is run with a source whose first rule now writes one instead of zero. The interpreter still agrees with its actual source. When compared against the original unaltered program's trajectory, each observer detects the changed tape after rule one and again after rule two despite the same decision and action count. This is an instrument control, not an observed defect.
* All 511 original and 63 revised cases already occur in the [earlier four-model comparison](../../rodger/results/cases.tsv). The prototype alone had already run the remaining 448 revised inputs in the [course audit](../../research-audit/course/both.tsv). The current experiment reuses these observations for consistency checks, adding 1,344 previously unpaired interpreter/program/input combinations for the other three implementations, plus the projected configurations on the full domain. Do not sum the overlapping evidence.

The prototype has a fixed-width state field with an explicit final flag. Rico Espluga and the book model renumber the sole final state to the second unary code. CS 154 supplies the final code after its table. No state has to encode both a final condition and outgoing rules. Neither program needs a stationary-move translation. For the [three original readers](../../observables/README.md), the observed boundaries are READY or ACCEPT, B1 to C1 or M6 to C7, and top-level search block 13 respectively. The [book reader](../../rodger/README.md) uses control 0 at the start of the program tape and 33 on acceptance. It recognizes a failed search at control 11 beyond the last record. The origins of growing work tapes are reconstructed from interval growth or extension states. The check of the head in original coordinates depends on this convention.

## Reproduce from the repository root

Use CPython 3.12, assertions enabled. The first command audits the stored observations, compares prior controls, checks predicted prototype costs and reproduces both summary tables without network access. The second requires a JDK 21 with java and javac on PATH. It runs JFLAP again in a temporary directory and checks all five TSVs byte for byte. The third checks the theorem with Lean 4.12.0 and its standard library.

```text
python -I -S -B paper4/paired/study.py
python -I -S -B paper4/paired/study.py --jar PATH_TO_JFLAP7.1.jar
python -I -S -B paper4/paired/check_lean.py --lean PATH_TO_LEAN
```

The physical experiment fetches three hash-pinned XML files into a temporary folder. For offline execution supply all three with `--rico PATH --cs154 PATH --book PATH`. To write a new set of observations, add `--out NEW_DIRECTORY`. The command refuses existing output directories. The prototype is read from the checkout. JFLAP 7.1 must be supplied separately. Each input must match the following SHA-256 digest.

| Input | SHA-256 |
| --- | --- |
| [JFLAP 7.1](https://www.jflap.org/jflaptmp/) | `a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406` |
| [Prototype](../../model/mtu.jff) | `fcf895c0473b93b0962632c863e1823ddf929f3a259d2671703cbce046cb05c9` |
| [Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/automatas/practica9/mtu/mtu-corregida.jff) | `84603c60ae027fae9dfc357ec69cf77c8290c9d288591d76efc20efe146943b8` |
| [CS 154](https://github.com/lyhng/universal-tm/blob/1ddbfb780541eb80e6a4495e223e36cb0e985773/src/main.jff) | `e001862eea66ee153405fc6760b9375b22a7dff5dc34f56c3e3d29b956f47773` |
| [Rodger and Finley](https://github.com/lawrencelin/JFLAP_v8.0/blob/08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff) | `2540092e7319a0c13f389f31ca5c38b0e7261f4116624a5b4364cb086fe8f2e5` |

## Sensitivity of the missing-verdict decision

The post hoc script `python -B paper4/paired/bounds.py` uses the unmodified teaching program and compares each replacement with the historical run. At a shared limit it keeps each available verdict. The comparison column in [bounds.csv](bounds.csv) discards a known verdict when its counterpart is missing and assigns both outcomes the full binary range. Both methods use all 511 indices in the estimand. All limits are in implementation-specific physical transitions, not host runtime. The first limit with a forced positive simulation gain and negative task gain differs across encodings. For Rico Espluga the methods tie. This experiment does not treat the four comparisons as independent replications.
