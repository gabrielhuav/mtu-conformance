# When Correct Outputs Hide Incorrect Simulations

*Differential Testing of Turing Machine Interpreters at Step Boundaries*

Working manuscript sections for review. Proposed author Gabriel Hurtado Avilés, ESCOM, Instituto Politécnico Nacional.

## Motivation and research question

The motivating example arose in the author's Theory of Computation course. Assignments from December 2024 already directed students to examine the [CS 154 implementation](https://github.com/lyhng/universal-tm/tree/1ddbfb780541eb80e6a4495e223e36cb0e985773) and the [four-tape interpreter of Copstein and Melo](https://github.com/rcopstein/universal-turing-machine/tree/6103b3a7491a002264da34b404dbf1998778c99c). Later teaching materials identified disagreements on two inputs and asked students to investigate the stationary move. These are distinct issues. Every transition in the motivating source machine moves right, so a missing encoding for a stationary move cannot explain either disagreement. [Rico Espluga's published implementation](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) addresses both aspects and serves as an experimental comparator.

The motivating machine accepts upon reaching its final state. It accepts `0101` after reading the first two symbols and leaves the suffix `01` unread. On `0000`, it reaches a blank with no applicable rule and halts without accepting. Conformance therefore requires preserving the stopping convention even when an alternative specification of the language would require consuming the entire input.

Our research question is whether inspecting the simulated configuration after each source transition can expose faults that disappear before termination, and under what test conditions this additional observation yields evidence beyond a complete terminal check.

## Semantic contract

We consider deterministic single-tape machines with a two-way infinite tape and a finite tape alphabet Γ containing a blank. A final state halts immediately. An undefined transition at a nonfinal state halts without acceptance. We compare the state, head coordinate and finite map of nonblank cells after initialization and after each completed source transition. Interpreter-specific work between these observations is counted separately. For encodings that shift the represented interval, the head coordinate is reconstructed from its initial position and changes to the interval. The relative contents are decoded directly.

The [preservation theorem and proof](../proof/demostracion.pdf) establish a simulation relation for the new four-tape interpreter on well-formed inputs. Initialization establishes the relation. A finite scan either selects the unique applicable rule or reports a missing rule. Execution of the selected record restores the relation for the successor configuration. Termination of each internal phase rules out an infinite internal run representing a finite computation. Induction on source steps gives agreement on every finite prefix and preservation and reflection of the two halting outcomes and divergence.

The [alphabet compiler](../alphabet/README.md) assigns each logical symbol a block of width b = max(1, ⌈log₂ |Γ|⌉). The logical blank occupies b physical blanks. For each complete source rule the compiled machine takes 2b steps for a stationary move or 3b for a left or right move. A missing rule takes b reads. These counts refer to the compiled machine. Each of its steps requires a further sequence of transitions of the universal interpreter. The [mechanized lemmas](../proof/README.md) cover the abstract simulation and block operations. A separate finite check compares the XML transition table with its specification. The Python compiler and Java runtime remain outside the mechanized proof.

## Paired evaluation

We encoded each source program for the new interpreter, Rico Espluga's revision and CS 154, preserving rule order. We ran all three in JFLAP 7.1. A direct Python implementation supplied reference configurations. A direct JFLAP execution of each ordinary machine independently checked its decision and number of executed rules. The [native comparison](../comparison/README.md) covered 877 program–input pairs from 19 machines using left and right moves. They comprise 511 inputs to the motivating machine, 63 to the CS 154 example, 63 to a variant requiring an end blank and 240 to 16 generated acyclic machines.

All three interpreters agreed with the 442 acceptances and 435 nonaccepting halts. Each reproduced all 2,210 observed configurations, comprising 877 initial configurations and 1,333 source transitions. The following counts include interpreter initialization.

| Program and input | Source outcome | Source steps | New interpreter | Rico Espluga | CS 154 |
| --- | --- | ---: | ---: | ---: | ---: |
| Course example, `0101` | Accept | 2 | 90 | 401 | 3,713 |
| Course example, `0000` | Halt without acceptance | 4 | 250 | 688 | 5,917 |
| All 877 native pairs | 442 accept | 1,333 | 120,896 | 482,156 | 4,170,464 |

The first two rows are included in the last row. The final three columns count interpreter transitions. The new interpreter used fewer transitions on each pair. Excluding the 357 zero-step runs and then the motivating program left 265 pairs with 56,855, 217,652 and 2,242,769 transitions, respectively. Initial representation lengths, symbol encodings and tape counts differ across implementations. The counts do not isolate the contribution of any one design choice or measure elapsed time.

We evaluated 32 additional pairs with stationary moves separately. CS 154 used a right move followed by a left move through a fresh auxiliary state that preserved the neighboring symbol. After aligning these steps, all three implementations agreed on 64 source configurations. The extended-alphabet study of the new interpreter covered 170 cases and 345 logical configurations with no observed discrepancies. These data do not establish arbitrary-alphabet support for the two comparison systems.

## What intermediate observations add

For terminating runs, let the terminal check compare outcome and final configuration, and let the stepwise check retain that check and additionally compare the entire sequence of source configurations. Every disagreement detected by the former is included in the latter by construction. The inclusion can be strict. Consider two programs starting on `0`. One writes `1` and stays in place. The other writes `0` and stays in place. A second rule for each possible symbol writes `0` and enters the same final state. The final configuration, outcome, move sequence and step count agree. Only the first intermediate configuration exposes the altered write.

We ran this [controlled perturbation](../observables/README.md) on all three interpreters. We changed the encoded source program and kept the interpreter files intact. The detector identified the first transition in each run. This demonstrates detector sensitivity to a specified error. It provides no evidence of a defect in any of the three unmodified interpreters.

The [separate mutation pilot](estudio.md) altered the new interpreter itself. Each of 54 variants changed one transition, affecting either the written symbol or the movement. Here the complete terminal check also compared the source step count and the recorded movement history. Among 864 terminating pairs designed to restore overwritten symbols, 68 were distinguished by the complete terminal check and 116 by the stepwise check. The number of distinct variants detected rose from 38 to 50. Among 11,256 terminating generated pairs, both checks detected exactly 925 discrepancies spanning 51 variants. Another 840 generated pairs reached a bound on at least one side and were excluded from this comparison. The 48 additional detections in the recovery family depend on test design. Estimating their prevalence in ordinary programs requires new evidence.

## Threats to validity and replication

The programs share generators and some encoders share source representations with the reference. The motivating program accounts for more than half the main inputs. The configurations within a run are dependent, the studies reuse some programs, and deliberately injected faults may differ from naturally occurring defects. The formal result applies to the new interpreter under its input contract. The other interpreters were assessed on the finite common domain. The [external-program study](external-results.md) addresses program selection, additional fault classes and bounded runs. The same team conducted both evaluations. The [technical appendix](conformance-appendix.pdf) adds a fourth interpreter, a second architecture for mutation testing, seven further programs and a mechanized cost result. Independent replication by another group remains open. The [paired data](../comparison/results/paired.tsv), [decoded observations](../observables/results/observations.tsv) and [provenance and acknowledgments](procedencia.md) provide the basis for that replication.
