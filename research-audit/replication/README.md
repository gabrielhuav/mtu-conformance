# Which mutations disappear when test oracles require decodable runs?

## Offline data and analysis, revision 3.2

This archive contains recorded results and analysis code. It reproduces the original primary and transfer tables in revisions 3.1 and 3.2 and the additional exploratory checks in 3.2. The manuscript and external simulator are separate. The SHA-256 of the original 3.1 manuscript is `cc153357d95935066ab4ef34d32d1071b0c9d12182df5fd3c1739e8f2d2f7fbb`.

Extract into a new directory and open a terminal there. Use CPython 3.12, standard library only. The command verifies input hashes, creates a new output directory, recomputes the results, and compares all nine outputs to expected TSV-listed SHA-256 hashes. A preexisting output directory stops the run. For another run extract into a fresh directory.

```text
python -I -S -B verify.py
```

### Evidence map

| Question | Output or input |
| --- | --- |
| Which unary outcomes are excluded? | output/table1.csv |
| What changes when stalls or cutoffs are flagged? | output/policies.csv |
| Which measurements underlie the illustration? | output/figure1.csv |
| Which counts, edits and program-resampling intervals enter the paper? | output/summary.json |
| What happens if we remove a family of changes? | output/sensitivity.csv, output/edits.csv |
| Which test suites expose each change? | output/tasks.csv, output/combinations.csv |
| Is the missing delimiter observed at the same action? | output/matched_extensions.csv |
| How do the other three book edits behave? | research-audit/rodger/summary.json and pairs.tsv |

To recreate the actual vector figure install ReportLab 4.4.9 into an environment with Python 3.12 and run the following from the extracted root. This rendering step is optional and separate from the offline numeric checks. It uses the underlying example records also audited by recount.py. The output is figure/fig1.pdf.

```text
python -m pip install reportlab==4.4.9
python -B figure/figures.py
```

### Selection and instrumentation

* Primary panel. Exclude previously used tables from the pinned Ligocki collection. Try inputs of 1, 2, 4, 8, 16 and 32 ones on the remaining 1,017 complete three-state machines. Among accepting runs with 8–64 actions retain the longest run per table, breaking ties by longer input. The manifest v2experiment/programs.tsv contains the resulting 204 line identifiers and words.
* Second panel. Increment, insertion and deletion take all nonempty binary words through length four. Reversal stops at length three. Duplication takes one to four ones. Addition uses positive unary operands up to three. Subtraction uses a positive minuend up to four and a positive subtrahend no greater than the minuend. There are 127 inputs across seven programs. The prepared direct reference also checks algebraic outputs within 256 actions. Study comparisons stop at 64 actions or 100,000 physical transitions.
* Cross each case with 82 fixed-width prototype changes or 50 four-tape unary changes as applicable. One transition changes on every visit. Activation means the unmodified execution visits it. The transfer panel runs the same unary changes in two stages, the two targeted edits in pairs.tsv and 48 in extra.tsv. Each row is an edit and input pair. A program, an edit and a pair are different units.
* The reference accepts on entry to a final state and rejects on missing rule. Compare source observations at initialization and each action. F compares decision, final source state, logical head and nonblank cells. FC adds action count. A compares the aligned sequence with decision. An activated pair needs two decisions and complete decoding for the semantic comparison. A malformed observation takes precedence in Table 1. A stalled interpreter has no enabled rule outside a stopping condition. A limit is inconclusive. See reproduction.md for the fields available to audit these classifications.
* The separate physical regression comparison uses the original run of the **same** implementation. For equal verdicts a 1 in a signature column denotes equality of that field. The unary tape-two grammar allows blocks of one to four zeros separated by a single one. The book machine uses one to four ones followed by zero. Ignore exterior blanks for the grammar. Preserve literal padding for the physical signature.
* The book probe changes all four blank-to-zero writes on tape two, one at a time. It checks a partial grammar on edited runs. It does not rescore the original F, FC or A estimand. See research-audit/rodger/plan.md for the design and README.md there for re-execution with the separate source package. Offline checks rejoin records and verify reported totals. The plan was fixed after seeing the 3.1 results and before the book runs. First-failure matching and the sensitivity analyses are exploratory.

This is a recount. The archive does not contain the original external programs, raw classroom files, the JFLAP binary, full traces of every execution or a reproduction by independent researchers. Use the companion source package for selection, guard definitions, full decoders and regeneration. See reproduction.md for limitations of the saved records.
