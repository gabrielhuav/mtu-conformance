# Audit two binary verdict contracts

[Download the single script](audit.py) and the [six-case example](example.csv). The script uses Python 3.12 and the standard library. It requires no network connection, simulator, reference tables or project imports.

## Run

From the repository root, with a new directory name for each run, use

```sh
python -I -S -B paper4/tool/audit.py paper4/tool/example.csv --out audit-result
```

If you downloaded just the two files, run `python -I -S -B audit.py example.csv --out audit-result` in their folder. The script refuses to overwrite an existing output directory.

## Input

Use a UTF-8 CSV with the exact header below and at least one data row. Keep case identifiers as text, including leading zeros.

```csv
case,task,source,old,new
0,R,R,A,R
010,R,A,R,A
011,R,A,R,A
0001,A,A,NA,A
0101,R,A,R,A
0110,R,A,R,A
```

* `case` is a unique, nonempty, printable identifier without leading or trailing whitespace. A repeated test needs its own index.
* `task` is the required verdict and `source` is the direct program verdict. Both use `A` or `R`. Keep these references fixed across the two implementations.
* `old` and `new` are the baseline and replacement verdicts. Each may also be `NA` when unobserved. The script never fills a missing cell with an assumed verdict.
* Empty cells, empty records, extra fields, repeated identifiers and other verdict strings fail validation. Standard CSV quoting is supported.

Each hidden cell can independently take either verdict. The bounds describe this set of possible records. They impose no link between repeated inputs, no distribution on missing values and no assumption that the replacement implements the program correctly. A genuinely divergent execution has no eventual verdict. Treat it separately if divergence matters to the contract.

## Read the results

`summary.json` reports the following quantities.

| Key | Interpretation |
| --- | --- |
| `n`, `coverage` | Number of indexed inputs and counts with both, only old, only new or neither verdict observed |
| `complete_pairs` | Error counts and gains on the subset with both verdicts. Errors and gains are null when that subset is empty |
| `bounds.G`, `bounds.C` | Inclusive ranges for simulation gain on rows where the two references agree or conflict, respectively |
| `bounds.S`, `bounds.H` | Inclusive ranges for simulation and task gains on the full input |
| `joint.weak`, `joint.strict` | Whether both gains reach at least 0 or at least 1, respectively, in all, some but not all, or no binary completions |
| `tradeoff` | Whether every completion forces S ≥ 1 and H ≤ −1, plus counts of available and useful cells and the minimum certificate size |

A gain is the old error count minus the new error count. Simulation uses the source reference. Task correctness uses the task reference. The jointly attainable pairs have the form (g + c, g − c) for integers g in G and c in C. Combining marginal extremes from S and H can otherwise describe an impossible pair.

The example uses six selected records from the [historical run](../../research-audit/course/cases.tsv) and the [prototype](../../research-audit/course/both.tsv) at a budget of 452 physical transitions. The old run on `0001` takes 525 transitions, so its verdict is hidden. Five complete pairs give S = 5 and H = −3. The six-row analysis gives S in [5,6] and H in [−3,−2]. These results describe this subset only.

## Recheck a minimum certificate

When every completion improves simulation and worsens the task, the program writes `certificate.csv`. The mask preserves every input ID and both references. It retains a smallest sufficient subset of the **observed interpreter verdicts** and replaces every other verdict with `NA`. If the signs are not forced, no certificate file is written and `minimum_cells` is null.

```sh
python -I -S -B paper4/tool/audit.py audit-result/certificate.csv --out certificate-check
```

For the example, the mask retains seven of eleven observed cells and the second report still shows `forced` equal to true. Ties within each credit type use input order, with the old verdict first. The optimum measures cells, not complete pairs, memory or execution time. The [formal development](../formal/README.md) proves the minimum under these assumptions.

## Test from a full checkout

```sh
python -I -S -B paper4/tool/test.py
```

The tests enumerate all binary completions for the 1,296 two-row observation patterns, check malformed inputs and exercise the example through the command line. They convert the course tables to the public CSV schema at every one of the [147 budgets](../budget.csv) and verify both [archived certificates](../witness.csv) by ID, side and verdict. At budgets 452 and 1,305 the full 511-row input requires 770 and 544 retained verdicts respectively. These comparisons use project files only in the test harness.
