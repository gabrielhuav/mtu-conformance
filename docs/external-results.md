# What survives the projection from interpreter states to source configurations?

*Working sections for the [second manuscript](manuscript-results.md). See the [bibliography](../literature/references.bib) and [experimental protocol](../replication/plan.md).*

## Relation to previous work

A simulation relation can associate a source transition with a sequence of target transitions, as in [Leroy's treatment of compiler correctness](https://doi.org/10.1007/s10817-009-9155-4). [Asperti and Ricciotti](https://doi.org/10.1016/j.tcs.2015.07.013) formalize the simulation of a Turing machine step, and [Forster et al.](https://doi.org/10.1145/3372885.3373816) verify universal simulation in Coq. JFLAP itself has a documented [three-tape universal machine](https://jflap.org/jflapbook/jflapbook2006.pdf#page=154). Our specific problem is operational. Given several existing interpreter files with incompatible encodings, which observations of an actual JFLAP run can be aligned with a direct execution of the source machine?

The distinction between a transient state discrepancy and a visible final failure has a long history. [Memon and Xie](https://doi.org/10.1109/ASE.2004.1342736) examined transient and persistent errors across events. [Li and Offutt](https://doi.org/10.1109/TSE.2016.2597136) varied how much program state was checked and how frequently. [Du et al.](https://doi.org/10.1145/3597503.3639179) studied propagation from an executed mutation to its observable effect. We apply these distinctions at two boundaries. The first maps interpreter configurations to logical machine steps. The second reduces a logical execution to its final observation. We ask what evidence each reduction removes.

## Experiment on externally authored programs

Before executing this battery we [recorded the selection rule, mutations and comparisons](https://github.com/gabrielhuav/mtu-conformance/commit/f02f937). We retrieved 34 complete two- and three-state tables with published halting times and tape populations from [Ligocki's catalog](https://github.com/sligocki/busy-beaver/tree/094686459c7b46fc7e374dd7bad5ca8a0ecced60/Machines/bb). We also used [Morphett's palindrome and concatenation examples](https://github.com/awmorp/turing/tree/896a32029b6cfe861ada2501cedb83910b16f525/machines). These programs predate the interpreter. Our team selected and adapted them. We used 34 blank-tape runs, 31 binary words of length at most four for palindrome recognition and 18 inputs for concatenation. The unmodified interpreter matched all 1,140 direct observations, including prefixes of six bounded runs.

We retained the pilot's 54 write and movement mutations and added 28 mutations affecting input copying, initial state loading, read matching and state updates. Each variant changes one transition of our four-tape interpreter. A comparison pairs one variant with one program and input. These 82 variants were not applied to the other two interpreters. All observer strategies use the same recorded runs. At 32 source transitions, a run still awaiting another instruction was treated as bounded. An internal limit of 100,000 interpreter transitions was never reached.

Of 6,806 pairs, both sides terminated in 5,966. Of the remaining 840, the common prefix already exhibited a difference in 564. We retained these as prefix observations and excluded all 840 from terminal comparisons.

| Observation on the 5,966 completed pairs | Pairs distinguished | Distinct variants detected |
| --- | ---: | ---: |
| Decision | 1,003 | 39 |
| Final decision, state, head and tape | 1,777 | 47 |
| Above plus step count and movement history | 1,787 | 47 |
| Initial, every fourth step and final | 1,805 | 47 |
| Initial, every second step and final | 1,807 | 47 |
| Every step, including initialization and termination | 1,807 | 47 |

The largest increment came from inspecting the final configuration. A further 20 pairs were distinguishable only when intermediate views were added to the complete terminal record. All 20 involved the palindrome program. Twelve involved input copying, six read matching and two writing. The five variants responsible were each distinguishable at termination on some other input. Thus, the stepwise check identified additional affected executions without increasing the number of distinct variants detected. Sampling every second step matched full observation here. A two-step restoration program from the pilot provides a counterexample to the generality of that result.

## Does the source program implement its intended task?

The source-level check exposed an independent discrepancy in the [published palindrome table, line 37](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L37). The table accepts both `0010` and `1011`. We retained the original program as the conformance reference and separately compared its decision to string reversal. In a follow-up study, an [independent evaluator of the original syntax](../source_case/palindrome.py) identified 52 false positives and 10 false negatives among all 511 binary words of length zero through eight. A single destination change that keeps the machine scanning left until the next blank resolved all 62 discrepancies. The [interval invariant](../source_case/invariant.md) gives a direct correctness argument for the proposed change. The clean universal interpreter faithfully reproduced each version's behavior.

We repeated the 82 mutations on the same 31 short inputs using the amended table. Of the 2,542 pairs per version, 2,442 completed with both versions. Within that intersection, the number of pairs distinguished by the full trajectory was 872 with either table. The complete terminal check distinguished 852 pairs with the published table and 844 with the amended one. All 20 intermediate-only cases persisted and eight more appeared. This sensitivity analysis uses the same task and variants and was designed after inspecting the main results.

## What logical traces miss

We subsequently instrumented the unmodified interpreter to record the first visit to each changed transition. The variants leave the read guards unchanged. Hence determinism makes the clean and altered executions identical until that first visit. At the visit, we copied the tapes and ran one transition in the altered model from the corresponding control state. All 2,389 reached pairs exhibited an immediate physical difference. Of these, 1,819 terminated on both sides. The remaining 4,147 completed pairs never reached the changed transition.

Among the 1,819 reached and completed pairs, 1,787 showed a difference in the full terminal record, 20 showed a difference only earlier in the logical trajectory and 12 agreed at every logical observation. These 12 all involved concatenation. On a blank, the altered matcher selected an earlier record for a different symbol. Both records write 1, move left and enter the same state. This explains why the logical trajectory recovers before the next boundary. The same variant did exhibit logical differences in bounded prefixes on other programs.

The earlier selection skips two failed comparisons and shortens the return scan. From our exact cost expression we [predicted a reduction of 56 interpreter transitions per occurrence](https://github.com/gabrielhuav/mtu-conformance/blob/d1b801a/replication/cost_hypothesis.md). A targeted rerun matched the prediction across all 414 recorded views of the 18 concatenation inputs, including six bounded prefixes. There were 31 occurrences and 1,736 fewer transitions. This is an implementation-specific consistency check. A valid optimization could likewise change the cost while preserving semantics.

## Scope of the finding

The sources of variation are clustered. Many of the 36 tables are closely related, and one task accounts for the entire observed gain over the terminal record. The held-out programs came from external authors, while selection, adaptation and testing were performed by the same team. The pilot had already informed the observation strategies. Of the 82 variants, 32 were never exercised and two were exercised only in bounded comparisons. Direct and interpreted execution share adapted transition tables. Observation frequencies were compared after recording, so there is no estimate of online overhead. The coverage, amended-table and cost analyses are exploratory. The subsequent [technical appendix](conformance-appendix.pdf) describes seven additional data-processing tasks and a second architecture for mutation testing. The operator families differ between implementations, so their detection counts cannot rank the interpreters.
