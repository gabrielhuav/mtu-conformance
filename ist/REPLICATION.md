# Replication package for Beyond output equivalence

Internal review snapshot. This material is private. It includes the authors' own interpreter, typed checks, data, analysis and formal sources. It excludes the JFLAP binary, external interpreters, private classroom records and earlier drafts. It has not been published or assigned a DOI.

## Offline audit

Extract the entire archive and work in its root. Run the following with Python 3.12 with assertions enabled. The first command verifies SHA-256 checksums of the contents and recounts the empirical tables, the palindrome classifications, the serialization replay and the positive and negative controls. The XML and transition-price checks are separate.

```text
python -B review/check.py
python -B proof/check_xml.py
python -B proof/cost.py
python -B simulator/build.py --check
python -B simulator/portable.py --check
node simulator/test.cjs
```

The Node test requires a recent Node.js runtime. Open `simulator/MTU.html` locally. For input `0101` one press of **Regla** produces Figure 1, the second reaches the accepting state at physical transition 90. The `0000` example exhausts the table at 250. The stationary example shows a correct restoration. Figure 2 compares the reference with its injected variant from `results/recovery.tsv`.

## Trace conventions

A case pairs a source machine and an input. A mutation pair additionally specifies a variant. The source trace is the reference. The clean interpreter must match it before analysis. In mutation tables, 1 indicates disagreement, 0 agreement and NA an unavailable terminal comparison. The field `first` is the index of the earliest differing source view. Index zero is the loaded input. An empty field indicates no recorded difference. A rejection after an unsuccessful search can repeat the last logical view. Treating that event as a new source step would inflate the counts.

| Evidence | Path |
| --- | --- |
| Four-way comparison | `rodger/results/cases.tsv`, with `trace` for the prototype and `book` for Rodger and Finley |
| External catalog and activation | `replication/results/pairs.tsv`, `replication/coverage/coverage.tsv` |
| Seven transducers | `independent/results/pairs32.tsv` and `pairs64.tsv` reuse the same pairs |
| Unary architecture | `architecture/results/pairs.tsv` |
| Palindrome specification | `source_case/results/cases.tsv` |
| Serialization and cost | `replication/order.tsv`, `cost_trials/results/trials.tsv` and `views.tsv` |
| Online observation | `observation_cost/results/times1.tsv` through `times5.tsv` |

## Optional formal checks and graphics

Lean 4.12.0 with its standard library checks each of these files independently. Phase costs are assumptions of the Lean cost theorem. It does not verify the XML parser or the Java engine.

```text
lean proof/Simulation.lean
lean proof/Blocks.lean
lean proof/cost_general/Cost.lean
```

Use a separate working copy to regenerate the four illustrations from the stored data with Python 3.12 and ReportLab 4.4.9. Run `python -B ist/figures.py`. With pdfLaTeX and BibTeX installed, `python -B ist/build.py` compiles the article using the numbered Elsevier template.

## Fresh runs

The archived-row audit does not rerun Java. To regenerate experimental traces, use JFLAP 7.1, the pinned external revisions and the commands in each component's README. Example commands and protocols are in Spanish. Some documentation links point to the complete private repository. For the common comparison see `comparison/` and `rodger/`. For the external panels see `replication/`, `independent/` and `architecture/`. For online timings and cost trials use `observation_cost/` and `cost_trials/`. Use a separate working directory for regeneration. The original timings describe one computer and will vary.
