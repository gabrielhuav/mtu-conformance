# A portability decision with two explicit dialects

[Design and prior issue](design.md) · [Native verdicts](records.csv) · [Recount](check.py) · [Results](summary.json)

The [FAQ expression](https://github.com/semver/semver/blob/f99d5485190a47c0863949e7da810a5553e0ed4d/semver.md) names Go and Python. The task uses the grammar in the same document. For a caller choosing the reference, the question is whether it needs [Python string semantics](https://docs.python.org/3.12/library/re.html) or [Go semantics](https://go.dev/src/regexp/syntax/doc.go). We compare the same pattern and untrimmed input under both. Each implementation agrees with its own documented rules throughout this test.

## Recount and replay

From the checkout or extracted results archive, with CPython 3.12 (Unicode 15.0.0), run one of the following.

```sh
python -I -S -B paper4/port/check.py
python -I -S -B paper4/port/check.py --go go
python -I -S -B paper4/port/check.py --go go --spec PATH_TO_SEMVER_MD
```

The first command checks the domain, grammar, scanner predictions, archived outcomes and both audits offline. The second retrieves the pinned Markdown document, verifies its SHA-256 and that of the sole named expression, and runs the two native engines. The third uses a local copy. Python 3.12.14 and Go 1.27.5 were used for the original pair. Go builds a standard-library helper with module lookup and toolchain downloads disabled. Neither the program text nor a binary toolchain is bundled.

## Inputs and observations

Each line starts with one unique UTF-8 string encoded in lowercase hex. This also protects embedded NULs, LF and CR on the Go wire. Decode with `bytes.fromhex(key).decode()`. The other columns are the insertion stratum, T, the Python and Go reference bits, the two engine observations (Go, Python) and three Python controls (ASCII flag, full match, both).

The three seeds contribute 20 insertion boundaries. Each of 670 non-ASCII decimal digits therefore gives 20 distinct tests. Eight positions permit a decimal continuation after an initial nonzero ASCII digit (two in 1.9.0 and three in each other seed). Three of the 20 LF insertions are terminal. Distinct strings from adjacent equal digits and across seeds count only once. No insertion can form a nonempty optional suffix after a three-component core, since the third field of each seed is just one digit. Thus a split into three ASCII numeric identifiers suffices for T. For M an independent scanner requires an ASCII initial digit, checks leading zeros and then uses the chosen digit and end rules. Its scope is this input domain only.

| Cases | Unique | Valid | Task errors in Go | Task errors in Python |
|---|---:|---:|---:|---:|
| Seeds | 3 | 3 | 0 | 0 |
| ASCII apart from LF | 2,521 | 151 | 0 | 0 |
| LF | 20 | 0 | 0 | 3 |
| Non-ASCII decimal | 13,400 | 0 | 0 | 5,360 |

Python's ASCII flag alone leaves three errors. Full consumption alone leaves 5,360. Both controls together remove all observed discrepancies. These controls change the caller's policy. The selected inputs target two known dialect differences and cannot estimate a real-world failure rate.

For the Go-to-Python change and Python reference, S = 5,363 and H = −5,363. With 10,726 shared cells and D = 15,945, 21,164 of 31,888 cells suffice and are necessary. With the Go reference, S = H = −5,363. The change in attribution depends entirely on the stated requirement. The [prior Unicode report](https://github.com/semver/semver/issues/1266) predates the experiment.
