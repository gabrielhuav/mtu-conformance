# How a missing separator returns

This exploratory replay follows one edit, `erase_095`, on the [204 further programs](../../v2experiment/programs.tsv). We ran JFLAP 7.1 on each clean and edited input. The 24 inputs that never execute transition 95 serve as negative controls.

## What the replay shows

The clean T2 grammar held at all 5,412 source boundaries. The edited runs had 5,176 boundaries on the 180 active inputs and 236 on the 24 inactive ones. A monitor checks the grammar at each boundary, remembers any violation and needs no clean execution. It flagged all 180 active runs and no controls. The clean execution in this replay supplies the comparison for investigating the cause. A terminal check alone misses the earlier violation in 91 runs.

The 180 active runs made 375 right extensions at row 95. Each produced a missing separator at the next source boundary. All 180 first omissions were repaired. Across all episodes, 286 were repaired in the following action, including 131 followed by a fresh omission within that same action. This left 155 valid immediately following boundaries. In the 89 runs with a final gap, the last action extended right and execution exited before another rewrite. These are repeated observations of one mechanism.

| Event | JFF row, counted from zero | Effect |
| --- | --- | --- |
| Right extension | 95, M3 → R1 | Clean writes 1. Edited leaves a blank. Both move right. |
| Return over the gap | 110, R4 → M6, versus 112 clean | Blank and 1 both lead right to the new block. |
| Next rewrite | 45, F1 → F2, versus 47 clean | The edited machine marks the blank with x. The clean machine marks 1 with x. Both now have the same exposed configuration. |
| Copy and clear | 54, F3 → F4, then 63, F5 → F5 | T4 receives x. Its original T2 cell is cleared. |
| Rebuild and delimit | 67, F6 → F6, then 72, F8 → F9 | T4 supplies x for the rebuilt T2. Row 72 replaces this x with 1. |

The marker first overwrites the original gap. The restored 1 occupies a different physical coordinate in all 286 repairs. The JFLAP array index alone would hide that displacement in 266 cases. A left move at head index zero prepends a blank, increasing the apparent index of every old cell by one. The runner checks each observed head change against the executed T2 move and subtracts cumulative prepends from the array index to obtain a fixed coordinate.

## Evidence

- [boundaries.tsv](boundaries.tsv) stores both T2 buffers at every source boundary and at exit. Reconstruct each as `left` underscores, the central string, then `right` underscores. In the edited column `=` repeats the clean central string. `head` is the shared zero-based buffer index. The C1 observation is step zero and each M6 → C7 increments the count. ACEPTA repeats the last count and is excluded from the boundary totals.
- [episodes.tsv](episodes.tsv) gives the microstep **after** each listed transition. Filter `episode=1` for first occurrences. Empty fields indicate exit before the next rewrite. The h95 and h72 columns are T2 indices immediately before the two writes. The x95 and x72 columns give their fixed coordinates. The h4 column gives the T4 marker index at copy and reload.
- [example.tsv](example.tsv) records literal clean and edited T2 snapshots for `bb3_0120`, input `1`, at the first omission, repair, intervening contacts, adjacent boundaries and exit. Snapshot prefixes give the head index after the transition. An underscore denotes a blank. The separate h, x and t4 columns refer to T2 index, fixed T2 coordinate and T4 index before the transition. At microstep 338 the gap is at index 4. Microstep 485 marks it. Microstep 514 writes 1 at index 3, with fixed coordinate −4 instead of 0. The next boundary is at 626 and acceptance at 2,093 after eight actions.

## Verification

From the project root, Python 3.12 with assertions enabled can recheck every recorded boundary, episode timing, the first invalid observations and the earlier [physical comparisons](../../v2experiment/unary/external/physical.tsv).

```text
python -B -m v3experiment.mechanism.check
```

To regenerate the trajectories, use JDK 21, the [pinned inputs](../../comparison/README.md) and the two separately obtained files. The runner checks their SHA-256 values. Omit `--verify` to replace the three TSV files.

```text
python -B -m v3experiment.mechanism.replay --jar path/to/JFLAP7.1.jar --rico path/to/interpreter.jff --verify
```

[Contact.java](Contact.java) labels transitions from the unique enabled XML guard before each real JFLAP step, checks the destination and tracks both executions in lockstep. It compares the control state at each step, and the heads and full buffers at each reported contact, source boundary and exit. [replay.py](replay.py) checks the contact sequence and marker locations. The offline audit can recompute the grammar and timing from stored observations. Rechecking the XML guards and the unarchived buffers requires regeneration.
