# External programs and two contracts

[Design recorded before extending the input grid](design.md) · [Cases](cases.tsv) · [Summary](summary.json) · [Counting argument](recurrence.md)

Does the source program solve the task? Does an interpreter faithfully simulate that program? The same input can answer the two questions differently. This comparison uses unmodified interpreters and source examples from public repositories. The one proposed correction changes a source program.

## Palindrome recognition

The first lines of [Morphett's palindrome2 table](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/machines/palindrome2.txt#L1-L7) state the task. Compare the word with its reverse. The [default sample in the interface](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/turing.html#L139) loads a different file, palindrome. The findings here are restricted to the pinned palindrome2 table.

| Source version | Length | Words | False positives | False negatives | Observations per interpreter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 0–8 | 511 | 52 | 10 | 7,386 |
| Published | 9–10 | 1,536 | 188 | 20 | 28,256 |
| One-target repair | 0–8 | 511 | 0 | 0 | 8,194 |
| One-target repair | 9–10 | 1,536 | 0 | 0 | 32,768 |

The published table accepted 0010 after nine source actions. The prototype accepted after 3,060 physical transitions and the three-tape machine after 5,828. The local repair changed the target of the wildcard rule in line 37 from 5i to 4i. Both interpreters now reject after ten source actions. The previous audit had already found this example and the 62 disagreements through length eight. This extension adds the paired execution on both systems and the exhaustive grid for lengths nine and ten. The [post hoc counting argument](recurrence.md) derives the exact error count at each length for the published source table.

The [direct reader](../../source_case/palindrome.py) uses the original five fields without expanding wildcards. It starts at the first symbol, or blank for the empty word, in state 0. It follows [exact-before-wildcard priority](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/jsturing.js#L388-L406) and the [documented handling of blanks, halts and stationary movement](https://github.com/awmorp/turing/blob/896a32029b6cfe861ada2501cedb83910b16f525/turing.html#L176-L195). We interpret halt-accept and halt-reject as the two verdicts. All cases reach one of them. We execute no third-party JavaScript.

Separately, the [adapter](../../replication/programs.py) expands wildcard entries over the working alphabet, retains the state names and designates halt-accept as final. Reaching halt-reject causes a missing-rule rejection without a further simulated action. In both source versions we check direct verdict and action count against this translation, then compare every read, logical state, head, action direction and resulting nonblank tape. The two checking paths share the explicit choice of halt semantics. Both subsequent interpreter runs share this translation, reference program and JFLAP engine.

## Output-producing controls

The [pre-existing task definitions and input ranges](../../independent/plan.md) cover two [Massaioli examples](https://github.com/fbbdev/turing/tree/3a223046b257668d361780622c81f5a0a88cef9f/examples) and five [Robertson programs](https://github.com/Robetron/Turing-Machines-JFLAP/tree/4e4174775e311a3229af32cf8b67fc9bbb24226f). The task oracle checks the entire output with exact cell positions. These specifications are our operational interpretation of the programs. They are not independent judgments by the source authors. For Massaioli we treat reaching halt as successful computation. For Robertson we retain the XML final states and translate symbols and empty blocks as described in the task definitions.

| Task | Inputs | Observations per interpreter | Longest computation in source actions |
| --- | ---: | ---: | ---: |
| Binary increment | 30 | 290 | 11 |
| Unary duplication | 4 | 138 | 65 |
| Unary addition | 9 | 72 | 9 |
| Unary subtraction | 10 | 320 | 63 |
| Reversal | 14 | 338 | 30 |
| Insertion | 30 | 286 | 10 |
| Deletion | 30 | 256 | 9 |
| Total | 127 | 1,700 | 65 |

All 127 outputs agree with the specified cells on both machines. The four-mark duplication reaches acceptance at action 65, just beyond the older 64-action budget. The result at 64 remains a censored prefix in the earlier experiment. We do not include output-producing cases in the palindrome error count.

## Execution and interpretation

The [fixed-width four-tape prototype](../../model/mtu.jff) and [Rodger–Finley three-tape model](https://github.com/lawrencelin/JFLAP_v8.0/blob/08a3189d33d78a55faa98c2106b746b31078489e/files/ex9-universal.jff) execute each of the 4,221 cases in JFLAP 7.1. These are 8,442 interpreter executions. The three-tape observer uses a temporary copy with only its source action limit changed. Both have limits of 256 actions and 500,000 physical transitions. All cases completed. The controller fails closed on malformed or incomplete records and produces no summary for a failed batch.

A view comprises phase, logical state, head coordinate and all nonblank cells. The four-tape check additionally validates movement history. Each interpreter matched the direct simulation on 78,304 observations. The total includes 70,449 source actions, 4,221 initial views and 3,634 extra missing-rule observations. The two implementations use different encodings and the physical transition counts should not be interpreted as normalized performance. The observed data establish bounded agreement. The [separate source recurrence](recurrence.md) holds for an arbitrary word length under the specified source semantics.

## Reproduction

Use Python 3.12 with assertions enabled. From the root of a full repository checkout, the following commands use only the standard library and require no network access.

```text
python -I -S -B paper4/cross/audit.py --legacy
python -I -S -B paper4/cross/cross.py
```

The standalone audit reads cases.tsv and lengths.tsv, recomputes the predicates and the coordinate-sensitive outputs, checks the exact word grids, counts and recurrence, and validates the recorded comparison flags. With the optional legacy flag it also checks 1,022 earlier direct palindrome records, 31 earlier interpreter pairs and 127 historical output controls. The second command verifies summary.json. Raw per-step histories are compared during replay and are not stored in the tables.

For execution, supply Java 21 and the separately obtained JFLAP 7.1 JAR. The first command below calls both interpreters and compares the generated case table and summary byte for byte. The second compares the derived recurrence with direct interpretation of all 32,767 source words of lengths 0–14 in both versions. The latter is separate from the JFLAP grid of lengths 0–10.

```text
python -I -S -B paper4/cross/cross.py --jar PATH_TO_JFLAP7.1.jar
python -I -S -B paper4/cross/recurrence.py
```

The default loaders fetch the pinned bytes of palindrome2.txt, ex9-universal.jff and the seven transducer programs, checking hashes. For offline execution, put those nine files in one folder retaining their original names and add `--inputs DIR` to cross.py and `--source DIR/palindrome2.txt` to recurrence.py. The hashes are recorded in [the input list](inputs.tsv). No external tables or binaries are bundled.

The optional `--write` switch on the two generation commands replaces tracked observations and is only for intentional data updates. In cases.tsv, lambda denotes the empty word. Preserve inputs as strings. For the two recognition programs the output columns hold A or R. For transducers those columns are coordinate and symbol pairs, with an empty field denoting a blank tape. Trace error means at least one observable discrepancy against the translated source. Task error is disagreement with the separately specified outcome.
