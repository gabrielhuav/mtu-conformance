"""Check the portability panel, optionally regenerating the two native runs."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import unicodedata as ud

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'tool'))
from audit import evaluate

URL = 'https://raw.githubusercontent.com/semver/semver/f99d5485190a47c0863949e7da810a5553e0ed4d/semver.md'
DOC = '33ebae1a97845991d0b916f3295a88b499e2ec71a6c1fe84c12429077b19ce08'
PATTERN = '8d45c09bdd5e2cc75960b0756a6e8edb36a18a61a03b7d25ff180ca6e241603e'
SEEDS = ('1.9.0', '1.10.0', '1.11.0')
COLUMNS = 'hex stratum T py_ref go_ref go py ascii full both'.split()


def domain():
    if ud.unidata_version != '15.0.0':
        raise SystemExit('Run with CPython 3.12 (Unicode 15.0.0)')
    alphabet = [chr(i) for i in range(0x110000) if i < 128 or ud.category(chr(i)) == 'Nd']
    words = {s: 'seed' for s in SEEDS}
    for s in SEEDS:
        for i in range(len(s)+1):
            for ch in alphabet:
                key = s[:i]+ch+s[i:]
                group = 'decimal' if ord(ch) >= 128 else 'LF' if ch == '\n' else 'ASCII'
                assert words.setdefault(key, group) == group
    return sorted(words.items())


def task(s):
    # Restricted grammar: no single insertion here can form a valid suffix.
    fields = s.split('.')
    return len(fields) == 3 and all(
        a == '0' or (a and a[0] in '123456789' and all('0' <= c <= '9' for c in a))
        for a in fields)


def source(s, unicode_digits, final_lf):
    # Independent scanner for the FAQ pattern on this finite edit domain.
    pos = 0
    for j in range(3):
        if j > 0:
            if s[pos:pos+1] != '.':
                return False
            pos += 1
        if pos >= len(s) or not '0' <= s[pos] <= '9':
            return False
        first = s[pos]
        pos += 1
        if first != '0':
            while pos < len(s) and (ud.category(s[pos]) == 'Nd' if unicode_digits
                                     else '0' <= s[pos] <= '9'):
                pos += 1
    return pos == len(s) or (final_lf and s[pos:] == '\n')


def bit(x):
    return 'A' if x else 'R'


def actual(samples, go, local):
    if local:
        doc = local.read_bytes()
    else:
        from urllib.request import urlopen
        with urlopen(URL, timeout=45) as response:
            doc = response.read()
    assert hashlib.sha256(doc).hexdigest() == DOC
    pattern, = [line for line in doc.splitlines() if line.startswith(b'^(?P<major>')]
    assert hashlib.sha256(pattern).hexdigest() == PATTERN
    wire = pattern+b'\n'+b''.join(s.encode().hex().encode()+b'\n' for s, _ in samples)
    env = dict(os.environ, GOTOOLCHAIN='local', GOPROXY='off', GOWORK='off')
    print(subprocess.check_output([go, 'version'], env=env, text=True).strip(), sys.version.split()[0])
    verdicts = subprocess.check_output([go, 'run', str(HERE/'match.go')], input=wire, env=env)
    regular = re.compile(pattern.decode())
    ascii_re = re.compile(pattern.decode(), re.ASCII)
    rows = []
    for (s, group), g in zip(samples, verdicts.decode().splitlines(), strict=True):
        rows.append([s.encode().hex(), group, bit(task(s)), bit(source(s, True, True)),
                     bit(source(s, False, False)), g, bit(regular.search(s)), bit(ascii_re.search(s)),
                     bit(regular.fullmatch(s)), bit(ascii_re.fullmatch(s))])
    return rows


def encode(rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(COLUMNS)
    w.writerows(rows)
    return buf.getvalue().encode()


def recount(samples, rows):
    counts = {}
    data = []
    for (s, group), row in zip(samples, rows, strict=True):
        key, label, t, m, z, u, v, a, f, b = row
        assert (key, label) == (s.encode().hex(), group)
        assert (t, m, z) == (bit(task(s)), bit(source(s, True, True)), bit(source(s, False, False)))
        assert (u, v, a, f, b) == (z, m, bit(source(s, False, True)), bit(source(s, True, False)), t)
        d = counts.setdefault(group, dict(n=0, valid=0, go=0, py=0, ascii=0, full=0, both=0))
        d['n'] += 1
        d['valid'] += int(t == 'A')
        for col, value in zip(COLUMNS[5:], [u,v,a,f,b], strict=True):
            d[col] += int(t != value)
        data.append(dict(case=key, task=t, source=m, old=u, new=v))
    result = dict(strata=counts)
    for dialect in ['Python','Go']:
        if dialect == 'Go':
            for record, row in zip(data, rows, strict=True):
                record['source'] = row[4]
        report, mask = evaluate(data)
        if mask:
            check, _ = evaluate(mask)
            assert check['tradeoff']['forced']
        result[dialect] = dict(report['complete_pairs'], minimum=report['tradeoff']['minimum_cells'])
    return (json.dumps(result, sort_keys=True, indent=2)+'\n').encode()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--go', help='Go executable. Replays native runs, downloading pinned input if needed')
    parser.add_argument('--spec', type=Path, help='local unmodified semver.md')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if not __debug__ or (args.write or args.spec) and not args.go:
        parser.error('Keep assertions enabled. --write and --spec require --go.')
    samples = domain()
    path, summary = HERE/'records.csv', HERE/'summary.json'
    if args.go:
        rows = actual(samples, args.go, args.spec)
    else:
        with path.open(newline='', encoding='ascii') as fp:
            lines = csv.reader(fp)
            assert next(lines) == COLUMNS
            rows = list(lines)
    output = recount(samples, rows)
    if args.write:
        path.write_bytes(encode(rows))
        summary.write_bytes(output)
    assert encode(rows) == path.read_bytes() and output == summary.read_bytes()
    print('Native replay' if args.go else 'Archived verdict check', len(rows), 'distinct strings')


if __name__ == '__main__':
    main()
