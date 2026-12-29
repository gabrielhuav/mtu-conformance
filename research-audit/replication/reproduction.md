# Offline recount of IST 3.1

The archived rows reproduce every cell of Table 1, the three regression policies for each unary panel, the five strips in Figure 1 and the read counts in S1. An independent tabulation found no numerical discrepancy in those results. This audit starts at the recorded observations. It does not establish that the original executions or the instruments that produced them were correct.

## Run

Use CPython 3.12 and the standard library. Supply the directory containing `v2experiment/` and `v3experiment/` as the first argument. From the directory containing `recount.py`, if the data directories are also there, run

```text
python -I -S recount.py . --out recount-output
```

Otherwise replace the dot with the extracted data root. The script writes four UTF-8 files after checking the inputs. A failed run raises an exception. Use a new output directory to avoid mistaking a previous result for a successful run.

| Output | Contents |
| --- | --- |
| `table1.csv` | Primary unary outcomes by eligibility, including row and column totals |
| `policies.csv` | Denominators, alerts, distinct edits, malformed runs and edits without alerts |
| `figure1.csv` | T2 buffers with padding, head and highlight indices, action and physical counts, XML rows |
| `summary.json` | Counts by panel and edit, omissions, excluded states, bootstrap intervals, stage-specific comparisons, tape grammar, S1 and the figure's final observation |

The following **20 TSV files** are sufficient. Each filename in the right column takes the extension `.tsv`.

| Directory | Names |
| --- | --- |
| `v2experiment` | programs |
| `v2experiment/prototype/results` | baseline, coverage, pairs |
| `v2experiment/unary/external` | baseline, clean_exits, invalid_exits, pairs, physical |
| `v3experiment/transfer` | clean, pairs, extra, physical, comparisons, snapshots |
| `v3experiment/mechanism` | boundaries, episodes, example |
| `v3experiment/context` | reads, returns |

## Audit record

I extracted `Paper-2-IST-v3.1-replication.zip` (SHA-256 `8e8706a6b355df7967af2cc089ef6794810049581f5f4a2313493125162f9d48`) outside the working tree. CPython 3.12.14 ran in isolated mode with site initialization disabled. The repository, extracted project and private inputs were absent from the import path. No project modules, published totals, external services or network requests were used in the calculation. Repeating the calculation with only the 20 files above produced identical bytes for all four outputs. On disposable copies, altering the time of the illustrated row 45 read, an exit count equality bit or the marker in the example caused three separate checks to fail.

### Eligibility and specification

Primary activation is checked against per-edit coverage in the prototype and the clean list of visited sites in unary. The script checks the case-by-edit grids, control outcomes and reference action counts. It derives eligibility from the presence of an invalid observation, physical termination and reference availability, then checks the stored status. It checks FC against F and the action counts, and A against the presence of a recorded first disagreement.

| Panel | Attempts | Active | Eligible | F | FC | A | Eligible / activated edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Prototype | 16,728 | 4,680 | 3,345 | 3,335 | 3,345 | 3,345 | 25 / 26 |
| Unary | 10,200 | 7,536 | 417 | 369 | 408 | 417 | 6 / 42 |
| Transfer | 6,350 | 5,022 | 504 | 502 | 502 | 504 | 11 / 44 |

The prototype loses `update_10_0` entirely at the action limit. Unary retains 190 programs. All nine unary FC misses have their first discrepancy at initialization under `erase_007`. Excluding that edit gives 365/365. Omitting another eligible edit gives 97.0–97.6%.

The bootstrap uses 10,000 common draws of 204 programs, in manifest order, with replacement via `random.Random(20261229).choices`. Each occurrence includes all edits for that program. The ratio uses summed detections. Inclusive 2.5th and 97.5th percentiles for FC/A are 100–100% in the prototype and 96.4200–99.0632% in unary. No denominator vanished. These intervals resample the observed programs and hold the edits fixed.

### Physical outcomes

A malformed observation takes precedence for Table 1 even when the run later stalls or reaches the limit. Among 5,237 malformed primary runs, 408 first record the failure at the terminal observation. The other 1,882 in the table's Other column have no recorded violation and lack a verdict. Physical exit checks first compare verdicts, then require equality in all eleven recorded fields for same-verdict pairs. The second and third policies add stalls and then limits as alerts.

| Policy | Unary alerts / considered | Edits alerted | Transfer alerts / considered | Edits alerted |
| --- | ---: | ---: | ---: | ---: |
| Paired exits | 3,684 / 3,775 | 30 | 2,159 / 2,276 | 29 |
| Include stalls | 6,509 / 6,600 | 42 | 3,882 / 3,999 | 40 |
| Include stalls and limits | 7,445 / 7,536 | 42 | 4,871 / 4,988 | 43 |

Transfer excludes 34 activations of `dup_1111` before applying any policy because its clean control stopped at 64 actions. Their recorded statuses are 22 INVALID, seven STUCK, two BOUND and three ref_bound. Their physical outcomes are three accepts, 12 rejects, 14 stalls and five limits. The two classifications describe the same 34 records.

All 91 equal unary exits and all 117 equal transfer exits involve `erase_095`. Only this edit escaped all three transfer policies. The 117 equal pairs span six tasks. Its remaining activation hit the limit in both runs. The reduced signature agreed with the full classification on all 3,775 original pairs and 2,113 later-stage transfer pairs. Of the 604 later same-verdict pairs, 509 differed in both selected fields, 85 in physical count alone and ten in T2 string alone.

### Figure 1 and S1

Figure 1 uses `bb3_0120` on input 1. The script joins event times to the episode, read and return logs, restores padding at source boundaries and compares the terminal record to the clean and edited runs. At step 338 the T2 strings are `__001000` and `__00_000`. Both show `__00x000_` at 485 and `_00100______` at 514 and 626. Both accept after eight actions and 2,093 physical transitions. Positions are zero-based. The CSV reconstructs the data underlying the graphic.

The grammar test removes exterior blanks and checks that every block between separators consists of one to four zeros. It finds no clean violation in 5,412 primary or 1,699 transfer observations. Among 375 primary gaps, 286 have a rewrite on the next action, including 131 with a new gap. The other 89 occur on the last action.

| Panel and run | 45 left | 45 interior | 47 interior | 110 interior | 112 interior |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary clean | 532 | 0 | 4,676 | 0 | 375 |
| Primary edited | 532 | 286 | 4,390 | 375 | 0 |
| Transfer clean | 356 | 0 | 1,216 | 0 | 158 |
| Transfer edited | 356 | 158 | 1,058 | 158 | 0 |

These are transition firings. The 444 edited interior reads on row 45 include 140 in primary runs with equal exits and 146 in primary runs with unequal exits. Transfer adds 149 in equal-exit runs and nine in the excluded cutoff. Multiple firings can lead to one final signature. Failed propagation at exit is supported for the 91 and 117 equal-exit runs. An individual local rewrite need not imply equality at exit.

## Evidence limits

- F and A are recorded scores. Full decoded histories for every pair are unavailable. The recount checks consistency without rescoring all histories.
- The physical tables store equality bits. Counts are cross-checked against the pair and control rows. For primary malformed exits, available T2 and T3 strings and heads permit extra checks. Full four-tape buffers for every pair are absent.
- The transfer table supplies activation flags. Site consistency is checked across edits, but the per-case clean site lists needed to derive activation independently are absent. Boundary snapshots cover clean controls and the two targeted edits. The other 48 edits have summary rows and same-verdict indicators.
- The figure and context checks compare archived records. The intermediate transitions are sampled. Verification of the live XML guards, simulator behavior, program selection and original execution requires a separate regeneration with the relevant third-party inputs, interpreter and JFLAP 7.1. The source archive does not bundle all of those inputs.
