# Regenerating the interpreter experiments

Use Python 3.12 with assertions enabled and a JDK 21 installation with `java` and `javac` on PATH. This source archive supplies the locally generated four-tape model and study harnesses. The other interpreters, JFLAP and input collections must be supplied separately.

With only the extracted archive, check the integrity manifest and prototype edits.

```text
python -I -S -B regenerate.py
```

For physical regeneration, place the original files named by `INPUTS.tsv` in one separate directory such as `../inputs`. Preserve their exact names and bytes. Use the official distribution for JFLAP 7.1. The remaining rows give revision-pinned raw sources. Each row specifies the expected SHA-256. A different version or line-ending conversion will fail validation.

```text
python -I -S -B regenerate.py --inputs ../inputs --probe
python -I -S -B regenerate.py --inputs ../inputs --probe --out ../fresh-run
python -I -S -B regenerate.py --compare ../fresh-run --probe
```

The first command validates inputs, derives the case selection and edits, and compiles the Java harnesses in a temporary directory. It does not execute the interpreters. The second repeats these checks and runs the experiments in a new directory. The third rechecks the generated TSVs. Omit `--probe` throughout to skip the separate three-tape follow-up and its one extra input. Use `--jobs 1` for a single worker during the 48-edit stage. The default is two.

## Input preparation

The core experiment uses 11 files. The three-tape probe adds one. Store all supplied files directly in the same input directory with no subdirectories.

| Source | Files | Role |
| --- | --- | --- |
| JFLAP 7.1 | `JFLAP7.1.jar` | Simulator and compilation dependency |
| Rico Espluga | `mtu-corregida.jff` | Four-tape unary interpreter |
| Ligocki | `2x2.txt`, `3x2.txt` | Previous-case exclusions and primary selection. The exclusion procedure reads both catalogs |
| Massaioli | `binaryIncr.txt`, `unaryDup.txt` | Increment and duplicate |
| Robertson | `Unary Addition.jff`, `Unary Subtraction.jff`, `Reversal.jff`, `Insert a Symbol.jff`, `Delete a Symbol.jff` | Five further transducer tasks |
| Rodger and Finley | `ex9-universal.jff` | Optional three-tape interpreter |

The launcher runs offline once these inputs are available. It points the catalog reader at the input directory and passes local paths for the interpreters and transducers. Some shared source modules also support older studies with their own network defaults. Use the launcher for this experiment. The compact `independent/plan.md` retains just the seven digests read by the transducer adapter.

## What runs

1. Rebuild the local prototype and compare its bytes to the pinned SHA-256. Generate the 82 prototype variants and check them against `replication/results/variants.tsv`. That file contains names and model digests. Derive the unary guard and edit lists from the supplied XML. Recompute the 204-program manifest and check the 127 transducer inputs against the direct simulator.
2. Run the prototype and unary panels on the selected programs. The unary post hoc and physical stages reuse the freshly generated pair records. The full interrupted prototype logs can remain under `v2experiment/prototype/run/` for diagnosis.
3. Trace the separator intervention and generate the figure records. Run the two targeted transfer edits, then the remaining 48. Replay the read contexts for both panels and check the three policies.
4. With `--probe`, run the separate experiment described in `research-audit/rodger/plan.md`. Its matched comparison needs the two unary pair tables generated earlier. The probe was designed after version 3.1. Keep its results separate from the primary rates.

Use a new output directory for each attempt. The launcher leaves the extracted sources and the supplied inputs unchanged. The run directory contains generated data and copies of the source files needed to interpret them. It can include physical observations derived from the supplied machines. The launcher does not package or upload that directory.

## Interpreting the checks

`SHA256SUMS` covers every archive member except itself. `EXPECTED.sha256` covers the 20 data tables used by the companion recount, two generated lists of unary guards and edits, and four optional probe tables. The comparison normalizes CRLF to LF in generated TSVs only. It checks all other bytes, including row order, padding and header names. Input validation and the source manifest check use the original bytes. Checksums detect changes against the specified versions. A successful match does not independently validate the instrumentation or establish when a protocol was fixed.

Use the companion recount script with the new run directory as its data root to recover the article tables, confidence intervals and figure values. The archived comparison hashes exclude unrelated earlier panels, intermediate logs, plots and manuscript files. Some imported helpers contain entry points for earlier studies whose extra datasets are outside this package.
