"""Build a deterministic course supplement, optionally testing a clean extraction."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from check import ORIGINAL, XML_SHA, JAR_SHA

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEST = HERE / "course-evidence.zip"
# The keys are the entire list of direct exports. There is no directory traversal.
FILES = {
    "README.md": HERE / "portable/README.md",
    "verify.py": HERE / "portable/verify.py",
    "comparison/compare.py": HERE / "portable/compare.py",
    "comparison/CompareJflap.java": HERE / "portable/CompareJflap.java",
    "examples/slide225.json": ROOT / "examples/slide225.json",
    "model/mtu.jff": ROOT / "model/mtu.jff",
    "research-audit/course/check.py": HERE / "check.py",
    "research-audit/course/both.py": HERE / "both.py",
    "research-audit/course/zeros.py": HERE / "zeros.py",
    "research-audit/course/zeros.md": HERE / "portable/zeros.md",
    "research-audit/course/cases.tsv": HERE / "cases.tsv",
    "research-audit/course/both.tsv": HERE / "both.tsv",
}
PAIRED = "comparison/results/paired.tsv"
ALLOWED = set(FILES) | {PAIRED, "SHA256SUMS"}
PINNED = {
    "model/mtu.jff": "fcf895c0473b93b0962632c863e1823ddf929f3a259d2671703cbce046cb05c9",
    "examples/slide225.json": "351471d69396bffc9d4d4fe5c0af83f0d9f3a63c67afe963232123c7eefb6c09",
    "research-audit/course/cases.tsv": "bb4f31b6d480f2c636f100c928fccb25f1c6f7bf04954eee87c8baf08661f720",
    "research-audit/course/both.tsv": "90b88f6336ce17350a95f8e719d867c8b32977d241ca0f96218c0389fa093111",
}


def digest(data):
    return sha256(data).hexdigest()


def earlier_pairs():
    # Project the earlier baseline before writing anything to the archive.
    fields = ["suite", "word", "trace", "steps", "trace_micro"]
    text = StringIO()
    writer = csv.writer(text, delimiter="\t", lineterminator="\n")
    writer.writerow(fields)
    seen = set()
    with (ROOT / PAIRED).open(encoding="utf-8") as src:
        for row in csv.DictReader(src, delimiter="\t"):
            if row["suite"] not in {"slide", "exact"}:
                continue
            s, w, outcome, steps, cost = values = [row[field] for field in fields]
            assert re.fullmatch(r"lambda|[01]{1,8}", w)
            assert outcome in ("A", "R") and steps.isdecimal() and cost.isdecimal()
            assert (s, w) not in seen
            seen.add((s, w))
            writer.writerow(values)
    assert len(seen) == 574
    return text.getvalue().encode("ascii")


def build():
    contents = {}
    for name, path in FILES.items():
        assert path.resolve(strict=True).is_relative_to(ROOT)
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        if name in PINNED:
            assert digest(raw) == PINNED[name], name
        contents[name] = raw
    contents[PAIRED] = earlier_pairs()
    contents["SHA256SUMS"] = "".join(
        f"{digest(contents[name])}  {name}\n" for name in sorted(contents)).encode("ascii")
    assert set(contents) == ALLOWED
    target = BytesIO()
    with ZipFile(target, mode="w", compression=ZIP_STORED) as z:
        for name, raw in sorted(contents.items()):
            text = raw.decode("utf-8")
            assert not re.search(r"(?i)((?<!\w)[A-Z]:[\\/]|/users/|/home/|[\w.]+@[\w.]+\.[a-z]+)", text), name
            assert str(ROOT).casefold() not in text.casefold()
            assert not re.search(r"(?i)(classroom\.google|docs\.google|drive\.google|github_pat_|ghp_)", text)
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, raw)
    return target.getvalue()


def clean_test(data, jar, original):
    with TemporaryDirectory(prefix="course-audit-") as tmp:
        base = Path(tmp)
        root = base / "replication"
        root.mkdir()
        assert not list(root.iterdir())
        with ZipFile(BytesIO(data)) as z:
            assert len(z.namelist()) == len(ALLOWED) and set(z.namelist()) == ALLOWED
            assert z.testzip() is None
            z.extractall(root)

        def run(*args):
            subprocess.run([sys.executable, "-E", "-s", "-B", *args], cwd=root,
                           check=True, timeout=240)

        run("verify.py")
        if jar:
            jar = jar.resolve(strict=True)
            assert digest(jar.read_bytes()) == JAR_SHA
            if original:
                xml = original.resolve(strict=True)
            else:
                xml = base / "original.jff"
                with urlopen(ORIGINAL, timeout=30) as response:
                    xml.write_bytes(response.read())
            assert digest(xml.read_bytes()) == XML_SHA
            folder = Path("research-audit/course")
            run(folder / "check.py", "--jar", jar, "--original", xml)
            run(folder / "both.py", "--jar", jar)
            run(folder / "zeros.py", "--original", xml)
            run("verify.py")
        assert {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()} == ALLOWED


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, help="Re-run all three experiments from the archive")
    p.add_argument("--original", type=Path, help="Local pinned historical XML for an offline run")
    p.add_argument("--verify", action="store_true", help="Check existing ZIP and sidecar without rewriting")
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O")
    if args.original and not args.jar:
        p.error("--original requires --jar")
    data = build()
    checksum = f"{digest(data)}  {DEST.name}\n".encode("ascii")
    sidecar = DEST.with_suffix(".zip.sha256")
    if args.verify:
        assert DEST.read_bytes() == data and sidecar.read_bytes() == checksum
    clean_test(data, args.jar, args.original)
    if not args.verify:
        DEST.write_bytes(data)
        sidecar.write_bytes(checksum)
    print(checksum.decode().strip())


if __name__ == "__main__":
    main()
