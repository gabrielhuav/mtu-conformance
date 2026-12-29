# Mutation tests and outcome selection

Review snapshot of the third manuscript. Start from the root of the extracted archive with Python 3.12 and assertions enabled. No study invokes a language model to classify a run. The private repository preserves the preceding releases separately.

## Recount recorded data offline

```text
python -B -m v2experiment.check
python -B -m v3experiment.outcomes.analysis
python -B -m v3experiment.mechanism.check
python -B -m v3experiment.transfer.study
python -B -m v3experiment.transfer.extend
python -B -m unittest v2experiment.prototype.test_study v2experiment.unary.test_study v3experiment.outcomes.test_analysis v3experiment.transfer.test_panel
python -B review/check.py
```

The last command verifies the archive manifest where present and checks earlier panels. None of these commands regenerates a physical run. The PDF can be rebuilt with ReportLab, pdfLaTeX, BibTeX and elsarticle via `python -B ist-v3/build.py --regenerate` in a working copy. Use the current build script for this manuscript even if older notes mention earlier manuscripts.

## Evidence by section

- Sections 2–3 use the [primary protocol](../v2experiment/plan.md), [204-program manifest](../v2experiment/programs.tsv), [decoded checks](../v2experiment/analysis.json) and [outcome audit](outcomes/README.md). The [table rows](outcomes/outcomes.tsv) distinguish semantic status from physical outcome. The separately recorded physical comparison contains Boolean equality indicators. The clean verdict is also the reference verdict on this panel.
- Section 4 uses a [lockstep replay](mechanism/README.md) of the clean and edited unary interpreter, the [375 omissions](mechanism/episodes.tsv) and [recorded example](mechanism/example.tsv). The 204 clean and 204 paired runs here trace a specific edit already scored in section 3. Do not add them to the primary sample.
- Section 5 uses the [targeted follow-up](transfer/plan.md) and the [additional 48-edit test](transfer/extension.md). [The counts](transfer/extension.json) separate stages. All 127 inputs were admitted. One clean run, dup_1111, reached the action limit, accounting for 34 activations without a clean decision. Of the other 4,988 activations, 1,723 stalled, 989 reached the limit and 2,276 exited. Of those, 1,550 differed in verdict. The other 726 have physical comparisons. Counts in pairs.tsv and extra.tsv are disjoint. The two files physical.tsv and comparisons.tsv hold same-verdict indicators for the two respective stages.
- FC is scored against the direct reference only on eligible runs. The regression check first compares verdicts and then the physical signature if both exit with the same verdict. After invalidity the action counter counts observed boundary crossings, which may lack any valid logical interpretation. A matched signature is an observation about this input. It does not imply mutant equivalence.

## Replay in JFLAP

Use JDK 21 and supply JFLAP 7.1 and Rico Espluga's pinned machine separately. See [input provenance](../comparison/README.md), [prototype](../v2experiment/prototype/README.md), [unary](../v2experiment/unary/README.md) and the [new mechanism replay](mechanism/README.md). To repeat the transducer runs, the source reader obtains seven external tables by pinned revisions and verifies their hashes. Alternatively supply `--local` with a directory containing the seven files listed in [the transducer protocol](../independent/plan.md).

```text
python -B -m v3experiment.transfer.study --jar path/to/JFLAP7.1.jar --rico path/to/mtu-corregida.jff
python -B -m v3experiment.transfer.extend --jar path/to/JFLAP7.1.jar --rico path/to/mtu-corregida.jff --jobs 2
```

The default compares with the archive. Use a separate working copy if choosing to write new observations. No proprietary simulator, third-party interpreter, course records or student grades are included.

## Targeted tape snapshots

[Recorded boundary strings](transfer/snapshots.tsv) cover the 127 clean transducer runs and both targeted edits at every available source boundary. They were captured on a second execution of those controls and two edits, with the original pair and exit tables checked for equality. The prefix before the colon is the head index. The split-based grammar test in [test_panel.py](transfer/test_panel.py) recomputes the flag independently of the main regular expression. There are 1,699 clean observations. The other 48 edits have summary rows and physical comparison flags only. All 604 equal-verdict comparisons of this second stage differ in at least one of the two selected fields. In the 1,509 other paired exits the verdict already differs.

## Follow-up for the minor revision

For the 3.1 article run `python -B -m v3experiment.context.check` and `python -B -m v3experiment.transfer.policies` from the package root. The [additional read audit](context/README.md) checks F1 and R4 visits before marking and on return from extension. The [policy script](transfer/policies.py) reconciles the outcome policies in the transducer panel. Use `python -B ist-v3-1/build.py --regenerate` in a separate working copy for the 3.1 manuscript. This path supersedes the earlier paper build instructions for the new archive.
