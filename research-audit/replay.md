# Verification of the release packages

The verification used a fresh working directory, CPython 3.12.14, Amazon Corretto 21.0.4 and JFLAP 7.1. One local execution took about eleven minutes. This is a repeat run with the project harness, with a separate analysis of the resulting tables. It is not an independent replication by a second laboratory.

## Execution from source

We extracted the [source archive](regeneration/IST-v3.1-regeneration.zip) separately from its twelve pinned inputs. After the preflight check we ran the launcher with `--inputs ../inputs --probe --out ../experiment`. This rebuilt the prototype and edits, selected the programs, compiled the Java harnesses and executed the primary panel, physical comparisons, mechanism traces, transducers and the book probe.

| Check | Result |
| --- | --- |
| Source manifest | 45 of 45 members verified |
| External input hashes | 12 of 12 matched |
| Original data tables | 20 of 20 matched |
| Guard and edit manifests | 2 of 2 matched |
| Three-tape follow-up | 4 of 4 tables matched |
| Recount using fresh records | Table, policies, figure values and summary identical |

The launcher normalizes line endings in generated tabular output for portability. A second comparison found identical bytes on this machine even before normalization. The final README was expanded after execution. The final ZIP verified the same generated directory with `python -I -S -B regenerate.py --compare ../experiment --probe`. Missing or modified dependencies and incomplete output directories failed validation.

## Offline recount

Two clean extractions of the [recount archive](replication/MTU-3.2-recount.zip) reproduced nine output files, including the post hoc sensitivity checks and the matched extension table. Rendering with ReportLab 4.4.9 reproduced the vector figure byte for byte. A modified copy of the input manifest failed the integrity check. This analysis operates on stored observations. For limitations of those fields see [reproduction.md](replication/reproduction.md).

## Classroom case and browser

The [standalone course package](course/course-evidence.zip) was extracted into a new folder. With a separately supplied original XML and JFLAP it reproduced the two tables, the four symbolic branches and the concrete counts for 1–28 zeros. The browser simulator passed 759 baseline cases with 2,491 observations and the interface tests for the separate-file and single-file builds. The new example rejects 0101 at 173 physical steps and accepts 0001 at 283.

## Integrity

The [release manifest](SHA256SUMS) lists the five download hashes. Each ZIP also includes an internal manifest. Source files under version control support a separate inspection of the assumptions. Neither a hash comparison nor a second run certifies the semantics of the simulator.
