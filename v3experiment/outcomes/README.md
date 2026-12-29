# Post hoc analysis of external activations

Run from the repository root with Python 3.12 and the standard library. The first command checks all saved tables. Append `--write` to regenerate them.

```text
python -B -m v3experiment.outcomes.analysis
python -B -m unittest v3experiment.outcomes.test_analysis
```

This audit uses the archived [v2](../../v2experiment/README.md) TSV files. It checks the full products of 204 programs and 82 prototype or 50 unary edits. It reconstructs activation from clean visits and joins by case and edit. No simulator runs here. For identical unary verdicts it relies on archived physical equality flags, checking both counters and, where saved, the T2 and T3 snapshots against separate records. Contents of T1 and T4 were never archived.

- [Outcomes](outcomes.tsv), [details](details.tsv) and [edits](edits.tsv) count activated pairs, distinct edits and prefix disagreements. The six outcome columns partition each row. Unary `signature_diff` and `equal` split matching verdicts by all eleven physical fields. Prototype `same_verdict` is unsplit because those fields are unavailable. `invalid` includes 408 first invalid readings at the stall itself. `other` means stalled or cut off without an invalid reading. D through A count positive decoded comparisons against the specification on complete pairs only. Elsewhere their contribution is zero because they are unscored.
- [Regression](regression.tsv) compares with clean runs of the same interpreter. V denotes the verdict, steps the instrumented crossing count, micro physical transitions, T the exposed tape contents and h the head index. After invalidity, crossings need not represent valid source actions. The `none` policy compares A/R exits only. STUCK adds observed stalls as alerts. BOUND adds 64-action cutoffs as budget alerts for sensitivity only. Such cutoffs are inconclusive about eventual termination. The usable denominator includes the selected outcomes. Missed edits are relative to all active edits in the group, including those with no usable run.
- [Leave-one-edit-out](omit.tsv) recomputes FC/A and regression alerts after removing each active edit. Regression uses V and all eleven fields for unary, V and both counters for the prototype. The two architectures have different available measurements.
- [Summary](summary.json) records the exploratory minimum for reproducing the **same alerted pairs** on these 3,775 unary exits. Five exits differ only in micro and 109 only in T2. Both fields are therefore necessary among the eleven. Together they suffice, even without V. All 2,880 changed verdicts also differ in both fields, checked from exit snapshots and counters. T2 alone reaches the same 30 edits but misses seven discordant exits. This is a property of this panel. The three constructed controls are separate from both products.
