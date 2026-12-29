# Unary interpreter replication

The [v2 protocol](../plan.md) fixes the external panel, the budgets and the nested scores. The [earlier protocol](../../architecture/plan.md) defines the 50 edits and the clean activation rule. We reuse [Run.java](../../architecture/Run.java), the [original study](../../architecture/study.py) and the [unary decoder](../../observables/check.py). The Java runner edits copies of the DOM in memory. No external JFF or JAR is included.

The **external** panel has 204 separate programs with one nonempty input each and a 64-action budget. The **legacy** replay has 83 cases on 36 programs with the original 32-action budget. Both allow 100,000 physical transitions per run. Keep the panels separate. The legacy replay checks all original fields of the 4,150 archived pairs, in order.

## Reproduction

Use Python 3.12, JDK 21 and the [pinned external files](../../comparison/README.md). Run from the repository root with assertions enabled. The selection code also checks the input manifest and the pinned source tables. Adjust the two paths to point to local copies.

```powershell
$jar = '../external/JFLAP7.1.jar'
$rico = '../external/mtu-corregida.jff'
python -B -m unittest architecture.test_study v2experiment.unary.test_study
foreach ($module in 'study', 'posthoc', 'physical') {
    python -B -m "v2experiment.unary.$module" --jar $jar --rico $rico --verify
    if ($LASTEXITCODE) { throw "External check failed for $module" }
    python -B -m "v2experiment.unary.$module" --jar $jar --rico $rico --legacy --verify
    if ($LASTEXITCODE) { throw "Legacy check failed for $module" }
}
```

Omit `--verify` to regenerate the tables in that order. Intermediate files stay in a temporary directory. Each stage checks the SHA-256 of JFLAP, the unary interpreter and the prototype. Each also checks the edit manifest, guards and clean agreement. The first stage runs the full product. The second replays clean runs, checks the saved physical exits and reruns the A−FC witnesses. The third separately replays the activated pairs with the same physical verdict as the reference.

## Reading the records

* `baseline.tsv` reports clean agreement separately for the prototype and unary interpreter. `sites` lists activated unary XML rows in zero-based document order. See the [sites](../../architecture/results/guards.tsv) and [edits](../../architecture/results/edits.tsv).
* `pairs.tsv` uses `case,variant` as the key. `active` counts a clean visit to the edited site with a successor. `raw_end` and `control` retain the physical outcome and control state. `micro` counts physical transitions. A or R in `ref_end` and `u_end` denotes a decision. STUCK, BOUND and LIMIT denote a stall, an action cutoff and a physical cutoff respectively. INVALID takes precedence in `u_end` if any observed view violated the decoder contract. `status=ref_bound` records a terminal variant with a bounded reference.
* `ref_steps` and `u_steps` count actions. The unary counter starts at −1, becomes zero on B1 → C1 after loading and advances on M6 → C7. An ACEPTA or C6 exit reading repeats the most recent boundary. Before initialization the counter stays at −1. After an invalid view the counter still reports observed control crossings, with no claim that every crossing implements a source action.
* `views` counts the valid prefix, `first` and `fields` locate its first disagreement with the aligned reference, and `prefix_diff` flags such disagreement. `invalid_at`, `invalid_step`, `invalid_phase` and `reason` describe the first invalid observation. The prefix comparison stops there. JFLAP continues to a physical outcome or budget.
* Only `status=complete` receives D, F, FC, T, E and A scores. The values 1, 0 and NA denote disagreement, agreement and no comparison. D checks the decision. F adds the last logical state, nonblank tape and head position. FC adds the action count. T adds the movement sequence inferred from consecutive positions. E adds the loaded configuration. A checks every aligned view. Even F uses a head origin tracked through changes in the represented interval. T also uses interior positions. These are retained-information comparisons.
* `raw_D` compares physical A/R and reference A/R even following an invalid observation. At every physical A/R, `local_valid` applies the state, block and cursor checks to that exit alone. `local_reason` reports any local decoding failure. `local_match` compares decoded state and nonblank cells relative to the head when an exit and reference decision are available. This field excludes the decision, the absolute head and the counter. Local success leaves the original invalid classification in place.
* `invalid_exits.tsv` records the first invalid observation and A/R exit on T2 and T3 for affected runs. Each value is the JFLAP head index, a colon and the buffer with underscores for physical blanks. `summary.json` tabulates the panel. A cell is a unique program and variant. Only the legacy panel can have multiple cases per cell.

## Additional checks after seeing the exit data

The following checks are post hoc. They leave the primary scores and denominator unchanged.

1. `clean_exits.tsv` gives the clean A/R snapshots. Among invalid runs with the same verdict, `posthoc.tsv` compares the literal T2 and T3 exit strings including both indices and all padding. It checks action and physical counts separately. `interior` requires that the first invalid step lie strictly between loading and the last action in both runs. The final three columns compare that boundary with the clean one at the same step. `first_missing_separator` requires exactly one 1 replaced by a blank immediately before the unchanged T2 head. Missing comparison boundaries give NA.
2. [Physical.java](Physical.java) reads the final four JFLAP buffers and head indices directly. It checks both terminal control identifiers and names, the action counter and the physical transition count. It rejects any run that fails to reproduce its earlier endpoint and counters. `physical.tsv` contains one flag per comparison, with 1 indicating equality. T1 to T4 refer to the individual `getContents()` strings and h1 to h4 to `getTapeHead()`. No T1 or T4 content is written to the archive. The 11 comparisons concern the exposed endpoint data. They do not imply equal intermediate behavior, identical machine definitions or recovery of an absolute logical origin.
3. `witnesses.tsv` lists the reconstructed movement sequences and every differing view index for complete pairs distinguished by A but missed by FC. The replay checks all fields against `pairs.tsv`. Every one of the nine external witnesses has a loading discrepancy at index zero. Two also have different movement histories at an equal action count.

| Panel | Invalid view | Physical A/R after invalidity | Same verdict | Also locally valid | Also same state and relative cells | Also same 11 endpoint fields |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| External | 5,237 | 3,358 | 478 | 107 | 94 | 91 |
| Legacy | 2,031 | 1,240 | 343 | 75 | 72 | 69 |

All rows in the last column come from `erase_095`. Each first failed at a strictly interior boundary, after a matching valid prefix. At that boundary, T3 and the physical count agreed and T2 differed in just one separator. See [external checks](external/posthoc.json) and [legacy checks](legacy/posthoc.json). The 91 external pairs involve 91 programs. The 69 legacy pairs involve 29 programs.

For example, in the legacy run of `erase_095` on `bb2_0001` the first post-load action ends at physical transition 211. The clean T2 snapshot is `5:__001000` and the edited snapshot is `5:__00_000`. The physical blank inside the represented tape violates its block format. At exit both executions have taken six actions and 1,052 physical transitions, and all eleven compared fields agree. The changed transition M3 → R1 normally writes the separator at the right edge. The edit leaves a blank at this site. This is a fault injected into an experimental copy.
