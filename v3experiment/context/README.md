# Where the interpreter reads a blank

This exploratory replay pairs the original unary interpreter with `erase_095` on the same 204 primary inputs and 127 transducer inputs. Both runs use JFLAP 7.1. The unit in this table is a transition firing. A single run can contribute several firings.

| Panel and build | 45, left blank | 45, interior blank | 47, interior 1 | 110, interior blank | 112, interior 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary clean | 532 | 0 | 4,676 | 0 | 375 |
| Primary edited | 532 | 286 | 4,390 | 375 | 0 |
| Transducers clean | 356 | 0 | 1,216 | 0 | 158 |
| Transducers edited | 356 | 158 | 1,058 | 158 | 0 |

All 331 clean runs used row 45. In every clean use the blank immediately preceded the first nonblank T2 cell. Neither build used any of the four rows at the right margin.

**Return across the extension.** The XML has one entry into states R1–R4. Row 95 writes 1 and advances. Rows 107–109 append three zeros. R4 scans left across zeros via 111 and finds the 1 via 112. With the edit, the blank left by 95 instead enables 110. Both 110 and 112 preserve the scanned symbol and move right to M6. In every recorded return the symbol was interior, followed by exactly three zeros.

**Next rewrite.** F1 moves left across zeros via 46. Rows 45 and 47 map a blank and a 1 respectively to x and enter F2. Every edited interior use of 45 coincided with a clean use of 47 at the same coordinate as the preceding return. All 286 primary cases of this event are traced in the [episode log](../mechanism/episodes.tsv). Another 89 primary returns led to exit without a subsequent rewrite. The 158 transducer events include 149 on 117 accepting pairs and nine on the one pair stopped at the 64-action bound. These are observations of local tolerance. They establish neither design intent nor equivalence on other inputs. The grammar checked by the monitor belongs to the decoder.

## Read the records

[reads.tsv](reads.tsv) contains all F1 → F2 contacts and [returns.tsv](returns.tsv) all R4 → M6 contacts. Each line gives a paired observation from the two executions. The row numbers are zero-based XML transition indices. The symbol `_` denotes blank. The microstep is the count after taking the recorded transition. The step is the last completed source action before the transition. All positions and symbols refer to T2 immediately before the transition. The two builds share the head index h and the inclusive range lo through hi from the first to the last nonblank cell. The fixed coordinate x subtracts cumulative left prepends from h.

For example, on `bb3_0120`, both builds used 45 at microstep 262, at h=0 and lo=1. At 304 the clean and edited runs used 112 and 110. At 485 they used 47 and 45. Both later contacts had h=4, x=0, lo=2 and hi=7.

## Recheck

Run from the project root with Python 3.12 and assertions enabled. The offline audit checks the recorded reads against the [primary boundaries](../mechanism/boundaries.tsv), [transducer snapshots](../transfer/snapshots.tsv) and primary episode timings. It checks the loaded block's left neighbor for F1 and the newly added block's left neighbor for R4.

```text
python -B -m v3experiment.context.check
```

To repeat the measurements, supply JDK 21, the pinned JFLAP and interpreter files and the [transducer inputs](../../independent/plan.md). Optionally specify `--local path/to/tables` to use the seven pinned transducer files offline. The default compares both TSV files with the archive. Add `--write` only to regenerate them.

```text
python -B -m v3experiment.context.replay --jar path/to/JFLAP7.1.jar --rico path/to/interpreter.jff
```

[replay.py](replay.py) checks hashes and the relevant XML structure. [Context.java](Context.java) uses the guard and coordinate tracking from [Contact.java](../mechanism/Contact.java). It observes both tapes before each listed transition, verifies the destination, and checks the post-transition symbol or buffer. Regeneration is necessary to recheck actual XML guards and reads.
