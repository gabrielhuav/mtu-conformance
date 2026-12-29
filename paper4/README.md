# Auditing interpreter changes when program semantics and task requirements disagree

**Gabriel Hurtado Avilés** · Universidad Autónoma Metropolitana, Unidad Azcapotzalco · Escuela Superior de Cómputo, Instituto Politécnico Nacional · [ORCID](https://orcid.org/0009-0002-5686-1822)

[Read the research paper](article/Paper-2-IST-v4.1.pdf) · [Editable LaTeX](article/Paper-2-IST-v4.1-LaTeX.zip) · [Reproduce the results](archive/MTU-4.1-results.zip) · [Use the audit tool](tool/README.md) · [Resumen en español](LEEME.md)

A test for a recognizer expects `0101` to be rejected. A historical interpreter rejects. Its replacement accepts. The source program ends at the first one, leaving two symbols unread. Which component should change?

The paper compares each implementation against **two references**, an independent task predicate and the operational meaning of a fixed program. It derives exact bounds when only one side of some comparisons has finished. A minimum certificate retains just enough observed verdicts to establish opposite directions on the full suite.

[Revision record](review/changes.md) · [Full-pair comparison and rollback](sensitivity.csv) · [Go and Python replay](port/README.md)

## Read the evidence

| Result | What can be checked |
| --- | --- |
| [The historical machine](historical/README.md) | Its complete acceptance language and transition counts for the pinned three-rule example. The proof uses a symbolic XML checker and induction. |
| [Two programs, four interpreters](paired/README.md) | 4,088 interpreted executions and 10,108 projected observations. The added blank check costs 11, 83 or 85 transitions on the prototype. |
| [Sharp bounds and minimum witnesses](formal/README.md) | Lean proofs of the attainable set, simultaneous decisions, and optimum size under masking of individual verdicts. |
| [147 budgets](budget.csv) and [retained verdicts](witness.csv) | Complete pairs can be misleading at 256. The signs are forced at 452. The full-data minimum is 544 of 1,022 interpreter verdicts. |
| [External programs](cross/README.md) | Two implementations reproduce 270 task errors of the palindrome program. The [recurrence](cross/recurrence.md) gives the exact counts by length. Seven transducer controls test structured outputs. |

These are finite test suites and proofs with stated hypotheses. Four interpreter comparisons on the same task do not constitute four independent replications. The prior course report by [Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) documents the right-end and final-state issues, recoding and a right-moving source blank test. The paired analysis here uses a left move. See the [course provenance](../docs/procedencia.md) and the [earlier three-way comparison](../research-audit/curso.md).

## Run a small example

With Python 3.12, from the repository root, use a new output directory for each run.

```sh
python -I -S -B paper4/tool/audit.py paper4/tool/example.csv --out audit-result
```

Read `summary.json` for both gain intervals and `certificate.csv` for the minimum subset. The [schema and worked example](tool/README.md) explain what an unknown value means. This tool does not depend on Java, JFLAP or a Turing machine.

## Reproduction levels

1. **Offline recount.** Extract [MTU-4.1-results.zip](archive/MTU-4.1-results.zip) into a new directory. Inside it, run `python -I -S -B verify.py`. The [archive guide](archive/README.md) distinguishes checks of saved records from execution.
2. **Proof checking.** With Lean 4.12.0 and its standard library, run the two commands below from the root of the checkout or extracted results archive. No Mathlib is needed.
3. **Physical replay.** From the full checkout, use JDK 21 on PATH and supply JFLAP 7.1 separately. The launcher retrieves the 12 small external program files into a temporary directory and verifies the 13 input hashes. To work offline, supply `--inputs DIRECTORY` containing the 12 non-JAR files with their exact [filenames and hashes](inputs.tsv). The original paired and external [design records](design.md) and [extension plan](cross/design.md) distinguish earlier results from later analyses.

```sh
python -B paper4/formal/check.py --lean PATH_TO_LEAN
python -B paper4/paired/check_lean.py --lean PATH_TO_LEAN
python -B paper4/replay.py --jar PATH_TO_JFLAP7.1.jar
```

The last command recompiles the Java readers, reruns the historical machine, the four-way comparison and the two-interpreter external study, and compares the regenerated records with those versioned here. Include `--lean PATH_TO_LEAN` to add both proof checks in the same run. No private course documents are needed.

For the separate SemVer port, run `python -I -S -B paper4/port/check.py --go go` from the checkout. See the [inputs, two dialects and controls](port/README.md). Run `python -I -S -B paper4/sensitivity.py` to check rollback decisions and the alternative whole-pair certificate.

## Rebuild the figures and article

From the checkout, use Python 3.12 with ReportLab 4.4.9, pdfLaTeX, BibTeX, Latin Modern and Elsevier's `elsarticle` class and numbered bibliography style.

```sh
python -B paper4/article/build.py --regenerate
```

The [plotting code](article/figures.py) reads the archived data directly. [Highlights](article/highlights.txt) are separate. The [source ZIP](article/Paper-2-IST-v4.1-LaTeX.zip) builds without a simulation run. The [release files](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.1) include a checksum manifest.

This is a working research paper prepared for consideration at *Information and Software Technology*. It supersedes the earlier short manuscript as the main research direction. The earlier study of mutants remains independently accessible at [v3.2](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v3.2). No journal review or acceptance is implied.
