# MTU conformance · Reproducibility package 4.1

This is the data and offline analysis supplement. It contains case records, projected observations, Python checks and Lean source files. Use the [versioned checkout](https://github.com/gabrielhuav/mtu-conformance/tree/v4.1) for the Java harnesses, XML generation, complete history of the experiments and associated documentation. You can perform the numerical checks below without a Git checkout, Java, Lean or a network connection.

## Run the offline checks

Extract the entire ZIP to a fresh directory. Open a terminal in the directory containing this file. With CPython 3.12, run

```text
python -I -S -B verify.py
```

No packages need to be installed. Leave assertions enabled. The script verifies the SHA-256 manifest, compares predictions against observations, then runs each analysis in an isolated Python process. A successful run ends with **PASS**. A failed assertion or hash mismatch stops the run with a nonzero exit code. All required observations are included and the checks do not write results back into the archive.

## Evidence map

| Question | Input records and program | What the offline check does |
| --- | --- | --- |
| When do a task, source and historical interpreter disagree? | `research-audit/course/cases.tsv`, `both.tsv`, `paper4/historical/certificate.py` | Compares the historical formula and verdict on 511 binary strings against the archived JFLAP observations. Recounts the disagreement partition. |
| Which conclusions survive omitted verdicts? | `paper4/budget.py`, `budget.csv` | Recomputes the bounds and checks the classifications across the recorded simulation budgets. |
| How many observations suffice to certify the opposing directions? | `paper4/witness.py`, `witness.csv` | Reconstructs the two selected sets, verifies the stored verdicts and deletion checks, and checks small instances exhaustively. |
| What changes after the source is repaired? | `paper4/paired/study.py`, `runs.tsv`, `views.tsv`, `calibration.tsv` | Checks 4,088 interpreted runs and 10,108 projected source observations. Recomputes `summary.tsv` and `differences.tsv` including the prototype's phase-cost predictions. The calibration is separate. |
| Do independent programs exhibit the same pattern? | `paper4/cross/audit.py`, `cases.tsv`, `cross.py` | Recomputes task predicates and expected transducer outputs. Checks 4,221 recorded cases, the per-stratum JSON summary and the recorded observer flags. |
| How does the palindrome error count grow? | `paper4/cross/recurrence.py`, `lengths.tsv` | Checks the recurrence against all binary words through length 14 and compares its decisions with 2,047 recorded source verdicts through length 10. |

Read `paper4/design.md` and the individual study notes for case selection, stopping conventions and scope. Observations reused across analyses are not additional independent cases. Counts of physical transitions depend on the interpreter and the initialization protocol.

## Additional checks in version 4.1

The verifier replays the marginal and joint decisions for all 147 caps and both change directions. It checks an alternative 272-pair certificate in the completed log. It also recomputes the SemVer domain using Python 3.12 (Unicode 15.0), both scanner predictions and the audits from archived verdicts. The native Go and Python regex executions can be repeated separately with `python -I -S -B paper4/port/check.py --go go` from the extracted root. That step downloads a pinned Markdown specification and runs a standard-library Go helper. For an offline replay add `--spec PATH_TO_SEMVER_MD`.

## Scope of the verification

A recount can identify contradictions in the recorded observations. It cannot certify the measurement code or repeat executions for which raw XML and Java tools are absent. In particular, the offline verifier evaluates the historical formula without running a symbolic XML proof. It checks the recorded flags of the external-program comparison without recreating every underlying tape. The full replay requires JDK 21, a separate copy of JFLAP 7.1, and hash-pinned third-party inputs documented in the [checkout](https://github.com/gabrielhuav/mtu-conformance/tree/v4.1/paper4). Use that checkout for commands which request an external program, an XML file, or a JAR.

The archive retains the study scripts and the Python helpers imported by the checks. The two older comparison files are reduced to their 574 classroom rows each. The transducer importer's `independent/plan.md` contains only the seven digests needed at import. Some original comments, legacy entry points and relative links in the accompanying source refer to files in the full checkout. The manuscript, third-party binaries, XML files and student submissions are outside this package.

## Generic audit and plotting

To use a six-case subset or adapt the binary comparison to another system, read the [tool guide](../tool/README.md). To generate the three vector plots with Python 3.12 and ReportLab 4.4.9, execute the following from this extracted directory. These commands do not perform any third-party simulation.

```text
python -I -S -B paper4/tool/audit.py paper4/tool/example.csv --out sample-audit
python -B paper4/article/figures.py
```

The first command writes a report and a minimum witness in the new sample-audit folder. The second writes fig1.pdf, fig2.pdf and fig3.pdf in paper4/article. The main verifier checks the tool and the separate comparison of the four decision thresholds in paper4/paired/bounds.csv.

## Optional formal checks

The offline verifier does not invoke Lean. With Lean 4.12.0 installed, run the following from the same extracted root.

```text
python -I -S -B paper4/formal/check.py --lean PATH_TO_LEAN
python -I -S -B paper4/paired/check_lean.py --lean PATH_TO_LEAN
```

The first command checks the two-contract bounds and the minimum disclosure arguments, then compares the Lean evaluation against the 147 recorded budget thresholds. The second Python command compiles `proof/cost_general/Cost.lean` and `paper4/paired/Repair.lean` in a temporary directory. The other Lean sources in `proof/` address the abstract simulation and block encoding. These checks do not establish end-to-end verification of JFLAP.
