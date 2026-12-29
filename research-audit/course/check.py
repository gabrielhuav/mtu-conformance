"""Reproduce the III-225 audit with Python 3.12, Java 21 and a local JFLAP 7.1 JAR."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
ORIGINAL = ("https://raw.githubusercontent.com/rcopstein/universal-turing-machine/"
            "6103b3a7491a002264da34b404dbf1998778c99c/Universal%20Turing%20Machine.jff")
XML_SHA = "57107174a4d707b9e9729f29b2f48e101637eb3a39861358d9e7e61e1f1ac89b"
JAR_SHA = "a22c095ddc56b18163e8ebeeef165b3a04cb570f35eb46b96105166e06c99406"
COMPAT_SHA = "7e1d8e316e9bc56a8f081396b39db70d2240724ec87295eaa24a09b1baf5ce91"
DIRECT_SHA = "4c1818407f0895192abb352130c54f6d032f9dc713e37c2f15de057fce0193e4"
TABLE = [(1, "0", "0", 2, "R"), (2, "0", "0", 2, "R"), (2, "1", "1", 3, "R")]
JAVA = r"""
import java.io.*;
import java.util.*;
import automata.Configuration;
import automata.turing.*;
import file.XMLCodec;

class Check225 {
    static TuringMachine load(String path) {
        return (TuringMachine) new XMLCodec().decode(new File(path), new HashMap<>());
    }

    static String run(TuringMachine m, String input) {
        var engine = new TMSimulator(m);
        var tapes = new String[m.tapes()];
        Arrays.fill(tapes, "");
        tapes[0] = input;
        var c = engine.getInitialConfigurations(tapes)[0];
        for (int i=0; i<=10000; i++) {
            Map<String,Configuration> next = new HashMap<>();
            if (!c.isAccept()) {
                for (var successor : engine.stepConfiguration(c)) {
                    if (!((TMConfiguration)successor).isHalted())
                        next.put(successor.toString(), successor);
                }
            }
            if (next.isEmpty()) {
                var q = c.getCurrentState();
                return (c.isAccept() ? "A" : "R")+" "+q.getID()+" "+q.getName()+" "+i;
            }
            if (next.size()!=1) throw new IllegalStateException("Multiple successors");
            c = next.values().iterator().next();
        }
        throw new IllegalStateException("Limit exceeded");
    }

    public static void main(String[] args) throws Exception {
        var direct = load(args[0]);
        var universal = load(args[1]);
        var stdin = new BufferedReader(new InputStreamReader(System.in));
        for (String line; (line = stdin.readLine()) != null;) {
            var fields = line.split(" ");
            String word = fields[0].equals("lambda") ? "" : fields[0];
            System.out.println(fields[0]+" "+run(direct, word)+" "+run(universal, fields[1]));
        }
    }
}
"""


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(w):
    records = ["1".join("0" * n for n in (s, int(a)+1, int(b)+1, t, {"L": 1, "R": 2}[d]))
               for s, a, b, t, d in TABLE]
    return "11".join(records) + "111" + "1".join("0" * (int(c)+1) for c in w)


def direct_xml():
    m = ET.fromstring("<structure><type>turing</type><tapes>1</tapes><automaton/></structure>")
    a = m.find("automaton")
    for i in (1, 2, 3):
        q = ET.SubElement(a, "state", id=str(i), name=f"q{i}")
        ET.SubElement(q, "x").text = str(i*100)
        ET.SubElement(q, "y").text = "100"
        if i != 2:
            ET.SubElement(q, "initial" if i == 1 else "final")
    for s, r, w, t, d in TABLE:
        tr = ET.SubElement(a, "transition")
        for name, value in zip(("from", "to", "read", "write", "move"), (s, t, r, w, d)):
            ET.SubElement(tr, name).text = str(value)
    return ET.tostring(m, encoding="utf-8", xml_declaration=True)


def compatible(raw):
    root = ET.fromstring(raw)
    a = root.find("automaton")
    assert len(a.findall("block")) == 35 and len(a.findall("transition")) == 89
    for block in a.findall("block"):
        placeholder = a.find(block.findtext("tag"))
        assert placeholder is not None and len(placeholder) == 0
        a.remove(placeholder)
        block.tag = "state"
        block.remove(block.find("tag"))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def xml_interpreter(raw):
    # The historical source has two states named F5. Identify states by ID.
    a = ET.fromstring(raw).find("automaton")
    names = {s.get("id"): s.get("name") for s in a.findall("block")}
    initial = a.find("block/initial/..").get("id")
    final = a.find("block/final/..").get("id")
    assert initial == "0" and final == "20"
    rules = defaultdict(list)
    for tr in a.findall("transition"):
        def fields(k):
            return tuple(tr.find(f"{k}[@tape='{i}']").text or "" for i in range(1, 5))
        rules[tr.findtext("from")].append((fields("read"), fields("write"),
                                           fields("move"), tr.findtext("to")))
    # The sole edge into the accepting ID checks only a blank on physical tape 2.
    entering = [(q, read) for q, choices in rules.items()
                for read, _, _, to in choices if to == final]
    assert entering == [("18", ("~", "", "~", "~"))]

    def run(text):
        tapes = [dict(enumerate(text)), {}, {}, {}]
        h = [0]*4
        q = initial
        for n in range(10001):
            read = [t.get(j, "") for t, j in zip(tapes, h)]
            enabled = [r for r in rules[q] if all(x in ("~", y) for x, y in zip(r[0], read))]
            if not enabled or q == final:
                return ["A" if q == final else "R", q, names[q], str(n)]
            assert len(enabled) == 1
            if enabled[0][3] == final:
                assert q == "18" and read[1] == ""
            _, write, move, q = enabled[0]
            for j in range(4):
                if write[j] != "~":
                    tapes[j][h[j]] = write[j]
                h[j] += {"L": -1, "R": 1, "S": 0}[move[j]]
        raise ValueError("Limit exceeded")

    return run

def experiment(args):
    assert digest(args.jar.read_bytes()) == JAR_SHA
    if args.original:
        raw = args.original.read_bytes()
    else:
        with urlopen(ORIGINAL, timeout=30) as response:
            raw = response.read()
    assert digest(raw) == XML_SHA
    run_xml = xml_interpreter(raw)
    words = [bin(n)[3:] for n in range(1, 512)]
    assert len(set(words)) == 511 and max(map(len, words)) == 8
    batch = "".join(f"{w or 'lambda'} {encode(w)}\n" for w in words)
    assert encode("0001") == "01010100100110010101001001100100100100010011101010100"
    assert encode("0101") == "010101001001100101010010011001001001000100111010010100"
    with TemporaryDirectory() as tmp:
        temp = Path(tmp)
        source, direct, historical = [temp / p for p in ("Check225.java", "m.jff", "u.jff")]
        source.write_text(JAVA, encoding="utf-8")
        if args.direct:
            assert digest(args.direct.read_bytes()) == DIRECT_SHA
            direct = args.direct
        else:
            direct.write_bytes(direct_xml())
        if args.compatible:
            assert digest(args.compatible.read_bytes()) == COMPAT_SHA
            historical = args.compatible
        else:
            historical.write_bytes(compatible(raw))
        resolved = subprocess.run(
            ["java", "-Djava.awt.headless=true", "-Xmx512m", "-cp", args.jar,
             source, direct, historical], input=batch, text=True, stdout=subprocess.PIPE,
            check=True, timeout=180)
    counts = Counter()
    buf = io.StringIO()
    out = csv.writer(buf, delimiter="\t", lineterminator="\n")
    out.writerow("word length exact direct direct_id direct_state direct_steps historical "
                 "historical_id historical_state historical_micro".split())
    known = {"0001": (4, 525), "1": (0, 160), "0101": (2, 419), "0000": (4, 477),
             "0": (1, 128), "010": (2, 386), "011": (2, 397)}
    for w, line in zip(words, resolved.stdout.splitlines(), strict=True):
        key, *fields = line.split()
        assert key == (w or "lambda")
        m, u = fields[:4], fields[4:]
        exact = "A" if re.fullmatch("0+1", w) else "R"
        zeros = len(w) - len(w.lstrip("0"))
        accepts = 0 < zeros < len(w)
        q = "3" if accepts else ("2" if zeros else "1")
        assert m == ["A" if accepts else "R", q, "q"+q, str(zeros + int(accepts))], w
        assert u == run_xml(encode(w)), w
        assert (u[0] == "A") == bool(re.fullmatch("0+1?", w)), w
        assert u[1] == ("20" if u[0] == "A" else "12")
        if w in known:
            assert (int(m[3]), int(u[3])) == known[w]
        counts[exact + m[0] + u[0]] += 1
        out.writerow([key, len(w), exact, *m, *u])
    assert counts == {"AAA": 7, "RAR": 240, "RRR": 256, "RRA": 8}
    return buf.getvalue().encode("utf-8"), counts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, required=True)
    p.add_argument("--original", type=Path, help="Local copy of the original JFF (default: download)")
    p.add_argument("--direct", type=Path, help="Optional classroom M")
    p.add_argument("--compatible", type=Path, help="Optional classroom U")
    p.add_argument("--out", type=Path, help="Write a new TSV instead of comparing the archived file")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O")
    raw, counts = experiment(args)
    if args.out:
        with args.out.open("xb") as dst:
            dst.write(raw)
    else:
        assert raw == (HERE / "cases.tsv").read_bytes(), "Different results"
    print(json.dumps(dict(counts), sort_keys=True), digest(raw))


if __name__ == "__main__":
    main()
