# When a source program and its interpreter disagree

**Reproduction supplement for Example 2, classroom case III-225**

A three-rule binary machine and a four-tape interpreter disagree on 248 of the 511 words of length zero through eight. The language stated for the example provides a third comparison. The historical interpreter accepts eight words outside that language. The three-rule source machine accepts 240. These sets are disjoint. The distinction matters when deciding what to repair.

## Read the evidence

| Input | Stated language | Three-rule source | Historical interpreter | What happens |
|---|---|---|---|---|
| `0001` | A | A in 4 | A in 525 | All agree |
| `0101` | R | A in 2 | R in 419 | Two symbols remain when the source enters its final state |
| `0000` | R | R in 4 | A in 477 | The interpreter accepts when the last zero has been passed |
| `0` | R | R in 1 | A in 128 | Shortest witness against both criteria |

A means acceptance. R means a halt without acceptance. Counts in the source column are source transitions. Counts in the interpreter column are physical transitions, including setup.

1. The [historical results](research-audit/course/cases.tsv) compare the target predicate, the reconstructed source and the historical implementation.
2. The [paired control](research-audit/course/both.tsv) keeps a single [research prototype](model/mtu.jff) unchanged while varying the source program. In 511 words per program, the prototype matches both sources on verdict and simulated step count. Changing the source removes all 240 target disagreements.
3. The [proof and certificate guide](research-audit/course/zeros.md) gives an induction for every nonempty string of zeros under a specified interpretation of the published XML. The argument explains the physical cost as well as the acceptance discrepancy.

## Reproduce

Use Python 3.12 with its standard library. Keep assertions enabled. Run from the extracted archive root. Use the Python 3.12 interpreter name available on your system.

**Offline table check.** This reads the included UTF-8 tables, validates the SHA-256 manifest, recomputes the predicates and checks the earlier baseline. It needs neither Java nor a network connection.

```sh
python -B verify.py
```

**Full reproduction.** Put the following two separately obtained files in a sibling folder called `external`, or substitute their paths in the commands. Keep file bytes and line endings unchanged. Install JDK 21 with `java` on PATH. Source-file mode runs the Java code headlessly. The historical XML check alone needs only Python and the XML.

| External dependency | SHA-256 |
|---|---|
| [JFLAP 7.1](https://www.jflap.org/) · `JFLAP7.1.jar` | `a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406` |
| [Historical XML at revision 6103b3a](https://raw.githubusercontent.com/rcopstein/universal-turing-machine/6103b3a7491a002264da34b404dbf1998778c99c/Universal%20Turing%20Machine.jff) · save as `original.jff` | `57107174a4d707b9e9729f29b2f48e101637eb3a39861358d9e7e61e1f1ac89b` |

```sh
python -B research-audit/course/check.py --jar ../external/JFLAP7.1.jar --original ../external/original.jff
python -B research-audit/course/both.py --jar ../external/JFLAP7.1.jar
python -B research-audit/course/zeros.py --original ../external/original.jff
```

All three commands run offline with these local dependencies. Omitting `--original` in the first or last command downloads just the pinned XML into memory. The JAR must be supplied separately. The programs reject different hashes. They need a writable system temporary directory. The optional classroom-specific switches of `check.py` are unnecessary. The public reconstruction uses the three rules below and maps the 35 empty XML blocks to ordinary states while preserving the 89 transitions. Neither the original XML nor the classroom files are included.

The first two commands compare regenerated results byte for byte. To keep a new TSV instead, append `--out ../new-file.tsv` with a different unused name for each command. A nonzero exit indicates a failed check. The table checker does not replace rerunning the engines.

### Expected results

| Check | Expected output |
|---|---|
| `verify.py` | 511 ordered words and 574 earlier pairs matched |
| `check.py` | AAA 7, RAR 240, RRA 8, RRR 256 in target, source, historical order |
| `both.py` | 2,044 JFLAP runs, 574 earlier pairs matched, 240 changed verdicts |
| `zeros.py` | Five symbolic phase counts and direct XML executions for n = 1 through 28 |

## Specifications and scope

Copstein and Melo's [report, §3.2, p. 4](https://github.com/rcopstein/universal-turing-machine/blob/6103b3a7491a002264da34b404dbf1998778c99c/Report.pdf#page=4) describes the language of a positive number of zeros followed by exactly one final one. It already reports the interruption on `0101`. The historical encoding contains rules and input with no separate final-state field. In the classroom reconstruction, q1 starts, q3 is final, acceptance occurs upon entry and a missing rule in a nonfinal state yields R. The [three rules](examples/slide225.json) preserve the read symbol and move right. A zero moves q1 to q2, additional zeros keep q2, and a one moves q2 to q3. The resulting language permits any suffix after that one.

The alternative table in [compare.py](comparison/compare.py) makes the third state a test state and adds one transition on blank to a fourth, final state. The transition preserves the blank and moves left. The same research prototype simulates both tables. The historical encoding is evaluated only with the original example. The [published revision by Rico Espluga, E2, E3 and §5](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) already diagnoses acceptance at the right edge and the missing final-state convention. The present comparison quantifies the three predictions and isolates the effect of changing the source. No priority claim is made.

The sweep followed the motivating examples. The input bound is exhaustive for this one binary task. The empty word uses an empty field after the separator. Excluding it removes one RRR row. Only the zero-family proposition extends beyond the bound. Direct Python and Java paths share the historical encoder, checked against the two printed examples. The Java and XML agreement is conditional on the documented block interpretation. These measurements establish neither a JFLAP engine defect nor general interpreter equivalence. They measure no educational outcome.

## Data dictionary and dependencies inside the archive

- `word` is text. Preserve leading zeros. `lambda` denotes the empty word. Tables are tab-separated with LF line endings.
- In `cases.tsv`, `exact` is mathematical membership. `direct` and `historical` are measured verdicts. Suffixes `_id` and `_state` identify terminal control states. `direct_steps` counts source rules and `historical_micro` counts physical transitions. Two historical states share the name F5. Only ID 20 accepts.
- In `both.tsv`, `target` is mathematical membership. Prefixes `slide` and `exact` select the original and blank-checking tables. Each has direct and prototype verdicts, a shared checked count of source steps and a prototype physical count. A prototype step is a completed transition out of its MOVE control.
- [Earlier pairs](comparison/results/paired.tsv) contains only five columns for the 511 original and 63 blank-checking cases previously run. The latter cover lengths zero through five. The new comparison adds 448 blank-checking pairs of lengths six through eight. Repeated runs are controls.
- The three experiment scripts and derived result tables are preserved. The packaged Python and Java helpers support only these two programs and their execution modes. The only packaged JFF is the project's generated research prototype. The course materials, student submissions, external JFFs and JFLAP runtime are excluded. The manifest checks file consistency. It does not certify origin or grant rights in external software.
