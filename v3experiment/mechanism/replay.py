"""Replay the paired separator intervention on the 204 further tables in JFLAP."""
import argparse
from collections import defaultdict
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from observables.check import HASHES, rico, tsv
from v2experiment.unary.study import inputs, read_table
from .check import HERE, ROOT, audit, files


def experiment(jar, rico_jff, tmp):
    for name, path in (("jar", jar), ("rico", rico_jff)):
        if sha256(path.read_bytes()).hexdigest() != HASHES[name]:
            raise ValueError("SHA-256 mismatch for " + name)
    cases, _ = inputs(False)
    tsv(tmp/"cases.tsv", ["case", "input"], ((k, rico(m,w)) for k,m,w,*_ in cases))
    subprocess.run(["javac", "-encoding", "UTF-8", "-cp", jar, "-d", tmp,
                    ROOT/"comparison/CompareJflap.java", ROOT/"observables/Snapshot.java",
                    ROOT/"architecture/Run.java", HERE/"Contact.java"], check=True)
    subprocess.run(["java", "-Djava.awt.headless=true", "-Xmx768m", "-Dfile.encoding=UTF-8",
                    "-cp", os.pathsep.join(map(str,(tmp, jar))), "Contact", rico_jff,
                    tmp/"cases.tsv", tmp/"raw.tsv"], check=True)


def summarize(tmp):
    grouped = defaultdict(list)
    for r in read_table(tmp/"raw.tsv"):
        grouped[r["case"]].append(r)
    episodes, boundaries = [], []
    for key, data in grouped.items():
        episode = 0
        for i, r in enumerate(data):
            if r["row"] in ("20","101","85"):
                head, original = r["clean"].split(":")
                changed_head, changed = r["edited"].split(":")
                assert head == changed_head
                left = len(original)-len(original.lstrip("_"))
                right = len(original)-len(original.rstrip("_"))
                assert original.strip("_") and changed.strip("_")
                assert changed == "_"*left + changed.strip("_") + "_"*right
                assert (changed == original) == (r["equal"] == "1")
                boundaries.append((key, r["step"], r["micro"], r["state"], head, left, right,
                                   original.strip("_"), changed.strip("_") if changed!=original else "="))
            if r["row"] != "95":
                continue
            episode += 1
            omit, revisit, bad, following = data[i:i+4]
            assert [x["row"] for x in (omit, revisit, bad)] == ["95", "110", "101"]
            assert revisit["clean_row"] == "112"
            assert all(x["equal"] == "0" for x in (omit, revisit, bad))
            assert (omit["h"], omit["x"]) == (revisit["h"], revisit["x"])
            assert int(bad["step"]) == int(omit["step"])+1
            event = [key, episode, bad["step"], bad["micro"], omit["micro"], revisit["micro"],
                     omit["h"], omit["x"]]
            if following["row"] == "85":
                assert following == data[-1]
                episodes.append(event + [""]*8)
                continue
            mark, copy, clear, load, write = path = data[i+3:i+8]
            assert [x["row"] for x in path] == ["45","54","63","67","72"]
            assert mark["clean_row"] == "47"
            assert all(x["equal"] == "1" and x["step"] == bad["step"] for x in path)
            assert all(x["x"] == omit["x"] for x in (mark, copy, clear))
            assert mark["h"] == omit["h"] and copy["t4"] == load["t4"]
            assert load["x"] == write["x"]
            episodes.append(event + [x["micro"] for x in path] + [copy["t4"],write["h"],write["x"]])
    tsv(tmp/"boundaries.tsv", "case step micro state head left right clean edited".split(), boundaries)
    tsv(tmp/"episodes.tsv", ("case episode step boundary omit95 revisit110 h95 x95 mark45 "
                              "copy54 clear63 load67 write72 h4 h72 x72").split(), episodes)
    example = [r for r in grouped["bb3_0120"] if int(r["micro"])<=626 or r["row"]=="85"]
    tsv(tmp/"example.tsv", example[0].keys(), (r.values() for r in example))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--rico", required=True, type=Path)
    parser.add_argument("--verify", action="store_true", help="Compare only, leave archives untouched")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="jflap-contact-") as folder:
        tmp = Path(folder)
        experiment(args.jar.resolve(), args.rico.resolve(), tmp)
        summarize(tmp)
        print(audit(tmp))
        for name in files:
            if args.verify:
                assert (tmp/name).read_text() == (HERE/name).read_text(), name
            else:
                (HERE/name).write_bytes((tmp/name).read_bytes())


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
