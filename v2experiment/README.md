# Testing interpreter exits

This private review snapshot accompanies the Short Communication for *Information and Software Technology*. It includes an earlier set of experiments for retrospective comparison. The principal study here uses the [frozen protocol](plan.md) and [program manifest](programs.tsv). The terminal replay, missing separator diagnostic and constructed controls are exploratory. Treat the older proof and simulator as supporting materials. They do not certify the new empirical result.

## Offline audit

From the extracted root containing this directory, run the following with Python 3.12, assertions enabled.

```text
python -B -m v2experiment.analysis
python -B -m v2experiment.flag
python -B -m v2experiment.check
python -B -m unittest v2experiment.prototype.test_study v2experiment.unary.test_study
python -B review/check.py
```

The first command recomputes [analysis.json](analysis.json) from the tables, including the paired program resampling. The second cross-checks each physical comparison and evaluates the sticky flag on the archived snapshots of the witnesses in [flag.json](flag.json). It uses the first invalid boundary and the exit. Clean validity at every boundary is a condition of baseline admission. The third command also checks initialization, the edit denominator and controls. These commands use plain Python. The last command verifies SHA256SUMS if present, then audits the older panels. Reading recorded comparisons is distinct from regenerating simulator trajectories.

## Regeneration

1. Use Python 3.12, JDK 21, the pinned table sources and the separately supplied simulator files. See [upstream inputs](../comparison/README.md). From the root run `python -B -m v2experiment.selection` to check the cohort.
2. Follow the [prototype](prototype/README.md) and [unary](unary/README.md) instructions. The latter includes both the earlier and new panels, an independent local exit read and a replay of physical comparisons. Keep those denominators separate.
3. Run `python -B -m v2experiment.controls path/to/JFLAP7.1.jar` to regenerate the designed cases in [controls.tsv](controls.tsv). Forty-eight simulator executions cover six inputs, the baseline and seven edits. The TSV retains the meaningful comparisons. The six log-only changes are consistency controls. They are not part of the estimate.
4. With ReportLab, pdfLaTeX, BibTeX and elsarticle installed, run `python -B ist-v2/build.py --regenerate`. The clean strip in the figure is reconstructed from the recorded one-cell comparison against a clean replay. The case and snapshots are in the unary legacy tables.

No JAR, third-party interpreter, classroom files, credentials or original student submissions are redistributed. This private internal package has no release DOI.
