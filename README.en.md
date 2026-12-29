**English** · [Español](README.md)　|　[Gabriel Hurtado Avilés](https://gabrielhuav.github.io/web/) · [ORCID](https://orcid.org/0009-0002-5686-1822)

![Universal Turing machine. The four tapes when the classroom program accepts 0101 after two source actions.](docs/mtu-en.svg)

<p align="center">
  <a href="https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU.html"><b>Download simulator</b></a>　 ·　 <a href="https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/mtu.jff"><b>JFLAP model</b></a>　 ·　 <a href="research-audit/three-oracles.md"><b>Read the case study</b></a>　 ·　 <a href="#reproduce-the-results"><b>Reproduce the results</b></a>
</p>

# Can faithful simulation give the wrong answer?

The target language consists of one or more zeros followed by a single final one. The string `0101` fails that test. Yet the classroom program enters its final state after reading just `01`. A faithful interpreter must accept, leaving two symbols unread.

This question grew out of the Theory of Computation course at ESCOM, IPN. The repository provides a [four-tape interpreter](model/mtu.jff), its [generator](tools/build.py), an offline simulator and controlled comparisons with other universal machines. The prototype has 20 states and 100 transitions.

## Research paper · Version 4.1

**[Auditing interpreter changes when program semantics and task requirements disagree](paper4/article/Paper-2-IST-v4.1.pdf)**

On 511 inputs from the teaching example, switching to the proposed interpreter removes 248 simulation disagreements. Task errors rise from 8 to 240. Repairing **the source program** removes all 240 errors. Four interpreters provide separate checks of the two changes.

How early can we prove that an update improves simulation and worsens task performance? On this suite, a cap of **452 transitions per run** suffices, with only 275 of 511 pairs complete. Given a full log and both fixed references, **544 of the 1,022 interpreter verdicts** form a smallest sufficient certificate. The theorems apply to binary comparisons under the assumptions in the paper.

[Study guide](paper4/README.md) · [Editable LaTeX](paper4/article/Paper-2-IST-v4.1-LaTeX.zip) · [Lean proofs](paper4/formal/README.md) · [Audit your own CSV](paper4/tool/README.md) · [Release 4.1](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v4.1)

The [simulated review](paper4/review/README.md) adds a 272-pair comparison and a [portability test of the SemVer expression](paper4/port/README.md) on 15,944 strings. Both engines obey their respective dialects. The assessment of fidelity changes with the semantics that the caller needs to preserve.

## Try the classroom example

1. Download [MTU.html](https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU.html) and open it in a browser. The interface is in Spanish. Select **III-225 · 0101** and press **Regla** twice.
2. At physical step **90** the simulator displays the four tapes shown above. The data head points at the third symbol. The history tape contains `RR`.
3. Select **Prueba de blanco · 0101** and press **Fin**. The revised program checks for blank after the one. It encounters zero and rejects at **173**. For **Prueba de blanco · 0001** it accepts at **283**.

Only the source program changes. Run the [same comparison on every binary word through length eight](research-audit/course/both.tsv).

| Interpreter and program | Source vs task | Interpreter vs source | Interpreter vs task |
| --- | ---: | ---: | ---: |
| Historical interpreter, classroom program | 240 | 248 | 8 |
| Prototype, classroom program | 240 | **0** | 240 |
| Prototype, blank-check program | **0** | **0** | **0** |

Each cell counts verdict disagreements on the same 511 inputs. In 240 cases the original interpreter happens to satisfy the task while disagreeing with the program. On eight inputs it disagrees with both. Replacing it with a faithful implementation increases task errors by 232. The [partition and its assumptions](research-audit/three-oracles.md) explain why.

The shortest input on which both checks fail is `0`. Under the historical XML semantics the interpreter accepts every nonempty string of zeros. Its cost is 128 transitions for one zero and **10n² + 71n + 33** for n ≥ 2. The [course supplement](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/course-evidence.zip) contains the argument and an executable symbolic certificate in English. The [Lean development](proof/cost_general/README.md) addresses a separate, conditional cost result for the prototype.

## Earlier mutation study · 3.2

### What can an exit check miss?

A separate study changes interpreter transitions. On the same 298 inputs, two analogous edits first violate the respective tape formats at the same logical action.

| Edited delimiter write | Same exit | Different exit | Cutoff | Stall |
| --- | ---: | ---: | ---: | ---: |
| Four tapes, Rico Espluga, row 95 | 208 | 89 | 1 | 0 |
| Three tapes, Rodger and Finley, row 17 | 0 | 0 | 0 | 298 |

Each comparison uses its own unmodified control. The second row has no paired decisions. The fraction of identical exits is undefined. These [targeted changes](research-audit/rodger/README.md) do not estimate how often real defects escape detection.

## Reproduce the results

**Article 4.1.** Extract the [results package](https://github.com/gabrielhuav/mtu-conformance/releases/download/v4.1/MTU-4.1-results.zip) in a fresh folder and run `python -I -S -B verify.py` there using Python 3.12. The recount works offline. The [guide](paper4/README.md) explains how to replay the simulations, check the Lean proofs and regenerate figures. [Verify downloads](paper4/SHA256SUMS).

### Historical packages from version 3.2

Extract each ZIP in a separate empty folder. Run the command in that folder. The first two checks work offline with the Python 3.12 standard library.

| Download | Coverage | Start here |
| --- | --- | --- |
| [Course evidence](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/course-evidence.zip) | All 511 words, both programs and the historical control | `python -B verify.py` |
| [Offline recount](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/MTU-3.2-recount.zip) | Nine files covering the table, figure values, policies, intervals, sensitivity and matched cases | `python -I -S -B verify.py` |
| [Execution sources](https://github.com/gabrielhuav/mtu-conformance/releases/download/v3.2/IST-v3.1-regeneration.zip) | Regenerate the prototype and variants. With external dependencies, rerun JFLAP and compare outputs | `python -I -S -B regenerate.py` |

The recount verifies the input manifest and hashes of all nine outputs. Install ReportLab 4.4.9 and run `python figure/figures.py` to regenerate the vector illustration. See the [full execution instructions](research-audit/regeneration/README.md) for JDK 21, JFLAP 7.1 and pinned third-party inputs. The source archive name preserves the original study version. Use `--probe` to include the subsequent three-tape experiment.

<details>
<summary><b>Run checks from a clone</b></summary>

```sh
git clone https://github.com/gabrielhuav/mtu-conformance.git
cd mtu-conformance
python -I -S -B research-audit/contrast.py
python -B research-audit/replication/recount.py . --out run/recount
python -B research-audit/rodger/run.py
node simulator/test.cjs
node docs/cover.cjs --check
```

</details>

**[Execution check](research-audit/replay.md)** · All 26 regenerated tables matched byte for byte starting in an empty directory.

[Protocol](v2experiment/plan.md) · [Evidence limits](research-audit/replication/reproduction.md) · [Per-edit counts](research-audit/scope/edits.csv) · [Downloads](https://github.com/gabrielhuav/mtu-conformance/releases/tag/v3.2)

[Research draft 3.2](ist-v3-2/Paper-2-IST-v3.2.pdf) · [Project history](HISTORIAL.md) · [File checksums](research-audit/SHA256SUMS)

## Origin and attribution

**[Gabriel Hurtado Avilés](https://gabrielhuav.github.io/web/)** · Departamento de Sistemas, UAM Azcapotzalco · Escuela Superior de Cómputo, IPN · Mexico City.

The example comes from [Rafael Copstein and Victor Melo](https://github.com/rcopstein/universal-turing-machine). The course posed the comparison and the encoding questions. We thank the students who explored them. [Juan Diego Rico Espluga](https://github.com/jr-devel/ISC-TEORIA_COMPUTACION/blob/8531d57b88c3037a2dfdaf05b37d7d3351079f46/Practicas/practica9/docs/practica9/03-correcciones-mtu.md) documented an earlier revision and identified the blank-acceptance issue. This project implements a separate design and tests both.

AI tools assisted with software, writing and analysis. Private classroom materials and third-party binaries are excluded from the downloads. Simulated reviews have no editorial status.
