# Four-tape interpreter

The [protocol](../plan.md) fixes the 204 selected programs, 82 variants and bounds.
Run from the repository root with Python 3.12, JDK 21 and JFLAP 7.1.
The [selection](../selection.py) uses the pinned external tables and verifies their
hashes. The JAR and external tables are supplied separately.

```powershell
python -B -m unittest v2experiment.prototype.test_study
python -B -m v2experiment.prototype.study --jar 'path/to/JFLAP7.1.jar' --verify
```

The first command checks the scorer and archived coverage without Java or network
access. The second regenerates the seven result files in a temporary folder and
compares every byte. Omit `--verify` to regenerate the results in place or supply
`--out` to choose a different folder. Interrupted runs retain the temporary logs.

## Measurements

[Observe.java](Observe.java) uses the JFLAP simulator and the existing
[decoder](../../tools/TraceJflap.java). Each successful physical transition out of
`MOVE` advances a separate counter. A search ending in `REJECT` without taking an
action leaves the counter unchanged. The head position comes from tape 2 and the
moving origin. The harness checks both the length and displacement of tape 4
against the counter and head at each decoded boundary. An inconsistency is an
invalid observation. The counter is independent of the history tape as a source
of information, although the instrumented run still reads and validates that tape.

The [guard generator](../../replication/coverage/check.py) checks the archived
variant hashes and identifies the modified transition. [Coverage.java](../../replication/coverage/Coverage.java)
counts visits to that transition on the clean trajectory and forks one physical
step at its first visit. The fork is separate from the full variant run.

| File in `results/` | Interpretation |
| --- | --- |
| `baseline.tsv` | One clean run per program, checked against every view from direct simulation |
| `variants.tsv` | SHA-256 of each generated XML file |
| `coverage.tsv` | Clean hits, first physical transition numbered from one, differing physical fields after the fork, clean length and end |
| `pairs.tsv` | Full Cartesian product with one input per program. `active` means at least one clean hit |
| `incidents.tsv` | Malformed views, stalls, physical limits and execution errors. The planned 64-action cutoff remains in `pairs.tsv` as `BOUND` |
| `witnesses.tsv` | First differing views and both terminal views for each completed A detection missed by F |
| `summary.json` | Hashes, denominators, counts of checks and discrepancies, detections on activated complete cells |

In `pairs.tsv`, `A` and `R` in the end columns mean acceptance and rejection.
The score columns follow the nested D, F, FC, T, E and A definitions in the
protocol. On complete rows A distinguishes different (1) from equal (0) traces.
Other rows have six `NA` values. `prefix_diff` compares the shared portion of the
ordered lists of valid observations. `first` gives the reference action index at
the first unequal pair and `fields` names the unequal components. A premature
rejection may be paired with the reference's next action, so this can be one
higher than the variant's final action count. A bound without a comparable
terminal view never supplies a decision score.

Both full runs completed without harness incidents and produced byte-identical
files. All 1,335 action cutoffs remain in the 16,728 attempts. All 4,680 activated
cells showed a physical change at the first fork. Among the 3,345 that completed,
F detected 3,335 and FC detected all 3,345. The ten additional cells involve nine
programs and four variants. The measurements do not estimate the runtime of a
reduced observer.
