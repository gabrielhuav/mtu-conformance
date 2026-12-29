"""Run the unmodified prototype and Rodger–Finley model on external source tables."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
import io
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from comparison.compare import HASHES
from independent import programs as tasks
from replication import programs as targets
from rodger import check as book
from source_case import palindrome as native
from tools.machine import Machine

BOUND = 256
MICRO = 500000
PROTO = ROOT / 'model' / 'mtu.jff'
FIELDS = ['step', 'phase', 'state', 'head', 'data', 'trace']
PHASE = {'V': 'READY', 'A': 'ACCEPT', 'R': 'REJECT', 'LIMIT': 'LIMIT'}


def install(tmp, jar, inputs):
    assert sha256(jar.read_bytes()).hexdigest() == HASHES['jar']
    assert sha256(PROTO.read_bytes()).hexdigest() == HASHES['trace']
    text = native.load(inputs / 'palindrome2.txt' if inputs else None)
    targets.CACHE = tmp
    (tmp / 'palindrome2.txt').write_bytes(text.encode('ascii'))
    rf = tmp / 'ex9-universal.jff'
    if inputs:
        rf = inputs / rf.name
    else:
        with urlopen(book.URL, timeout=30) as resp:
            rf.write_bytes(resp.read(28000))
    assert sha256(rf.read_bytes()).hexdigest() == book.DIGEST
    # The existing three-tape reader fixes the boundary cutoff at 32. Only
    # raise its ceiling, in a temporary copy. No JFF edits are made.
    reader = (ROOT / 'rodger/RunBook.java').read_text(encoding='utf8')
    assert reader.count('views++ == 32;') == 1
    (tmp / 'RunBook.java').write_bytes(reader.replace(
        'views++ == 32;', 'views++ == 256;').encode())
    subprocess.run(['javac', '-encoding', 'UTF-8', '-cp', jar, '-d', tmp,
                    ROOT / 'tools/TraceJflap.java', ROOT / 'comparison/CompareJflap.java',
                    tmp / 'RunBook.java'], check=True)
    return native.parse(text), rf


def native_check(key, rules, word, m, ref):
    verdict, actions = native.run(rules, word, BOUND)
    assert verdict in ('A', 'R') and verdict == ref[-1][1][0]
    assert int(ref[-1][0]) == len(actions)
    # Compare direct source actions in the unexpanded syntax, including halt
    # state identity, pre-action read, target, head, direction and full tape.
    cells = dict(enumerate(word))
    for step, q, h, read, line, r, k in actions:
        before, after = ref[step-1:step+1]
        assert before[2:4] == (m.codes[q], str(h))
        assert read == cells.get(h, '_')
        b, move, dest, source_line = native.lookup(rules, q, read)
        assert source_line == line and dest == r and move.upper().replace('*', 'S') == after[5][-1]
        if b == '_':
            cells.pop(h, None)
        elif b != '*':
            cells[h] = b
        content = ','.join(f'{i}:{cells[i]}' for i in sorted(cells))
        assert after[2:5] == (m.codes[r], str(k), content), (key, step, after)
    return sum(a[4] == 37 for a in actions)


def cases(original, inputs):
    m = targets.translate('palindrome2')
    assert len(original) == 26
    # The wildcard at line 37 expands to both binary symbols and X (unreachable).
    assert [a for q, a, b, d, t in m.rules if q == '4i' and a != 'B'] == ['0', '1', 'X']
    repaired = Machine(m.states, m.start, m.finals, tuple(
        (q, a, b, d, '4i' if q == '4i' and a != 'B' else t) for q, a, b, d, t in m.rules))
    for label, program, table in [('published', m, original), ('repair', repaired, native.variant(original))]:
        for n in range(11):
            for bits in product('01', repeat=n):
                w = ''.join(bits)
                key = label + '_' + (w or 'lambda')
                ref = list(targets.reference(program, w, BOUND))
                visits = native_check(key, table, w, program, ref)
                yield key, label, w, program, ref, 'A' if w == w[::-1] else 'R', visits
    for key, program, w, output, ref in tasks.prepared(inputs):
        # Repeat the independent algebraic specification with position-sensitive
        # comparisons. Empty output means every cell must be blank.
        task = key.split('_')[0]
        expected = dict((arg, (s, j)) for arg, s, j in tasks.tasks(task))[w]
        assert output == expected[0]
        cells = ','.join(f'{i}:{x}' for i, x in enumerate(output, expected[1]))
        yield key, task, w, program, ref, cells, ''


def execute(tmp, jar, rf, batch, proto):
    src = tmp / 'inputs.tsv'
    if proto:
        data = 'id\tinput\n' + ''.join(key + '\t' + m.encode(w) + '\n'
                                        for key, _, w, m, *_ in batch)
        driver, model, col = 'TraceJflap', PROTO, 'id'
    else:
        data = ''.join('\t'.join([key, *book.encode(m, w)]) + '\n' for key, _, w, m, *_ in batch)
        driver, model, col = 'RunBook', rf, 'tag'
    src.write_bytes(data.encode())
    r = subprocess.run(['java', '-Xmx512m', '-Dfile.encoding=UTF-8', '-Djava.awt.headless=true',
                        f'-Dmtu.steps={BOUND}', f'-Dmtu.micro={MICRO}', '-cp',
                        os.pathsep.join(map(str, [tmp, jar])), driver, model, src],
                       stdout=subprocess.PIPE, check=True)
    rows = defaultdict(list)
    for row in csv.DictReader(io.StringIO(r.stdout.decode('utf8')), delimiter='\t'):
        rows[row[col]].append(row)
    assert set(rows) == {case[0] for case in batch} and len(rows) == len(batch)
    return rows


def score(data, w, m, ref, goal, palindrome, proto):
    obs = []
    for j, r in enumerate(data):
        if proto:
            view = tuple(r[k] for k in FIELDS)
        else:
            q, h, cells = book.project(m, w, r)
            # Rodger–Finley has no movement log. Rejection follows an unsuccessful
            # lookup, hence no new simulated action on the R observation.
            view = (str(j-int(r['event']=='R')), PHASE[r['event']], m.codes[q], h, cells)
        obs.append(view)
    exact = len(ref) == len(obs) and all(
        x == y[:len(x)] for x, y in zip(obs, ref))
    last = obs[-1]
    assert last[1] in ('ACCEPT', 'REJECT'), last
    output = last[1][0] if palindrome else last[4]
    error = output != goal or (not palindrome and last[1] != 'ACCEPT')
    return output, int(error), int(not exact), len(obs), int(data[-1]['micro'])


def measure(tmp, jar, inputs):
    original, rf = install(tmp, jar, inputs)
    batch = list(cases(original, inputs))
    assert len(batch) == 2 * 2047 + 127
    print('Executing', len(batch), 'cases on each interpreter.', flush=True)
    proto = execute(tmp, jar, rf, batch, True)
    print('Prototype complete.', flush=True)
    other = execute(tmp, jar, rf, batch, False)
    print('Three-tape run complete.', flush=True)
    for key, label, w, m, ref, goal, visits in batch:
        pal = label in ('published', 'repair')
        final = ref[-1]
        src = final[1][0] if pal else final[4]
        assert final[1] in ('ACCEPT', 'REJECT')
        record = dict(case=key, program=label, word=w or 'lambda',
                      stratum=('0-8' if len(w)<=8 else '9-10') if pal else 'output',
                      task=goal, source=src, steps=final[0], uses37=visits,
                      source_task_error=int(src != goal or (not pal and final[1] != 'ACCEPT')))
        for name, data in [('prototype', proto), ('book', other)]:
            values = score(data[key], w, m, ref, goal, pal, name=='prototype')
            for field, x in zip(['output', 'task_error', 'trace_error', 'views', 'micro'],
                                values, strict=True):
                record[name+'_'+field] = x
        yield record


def summary(records):
    groups = defaultdict(list)
    for r in records:
        groups[r['program'] + '_' + r['stratum']].append(r)
    out = {}
    for key, rows in groups.items():
        def total(k):
            return sum(int(r[k]) for r in rows)
        bucket = dict(cases=len(rows), steps=total('steps'), max_steps=max(int(r['steps']) for r in rows),
                      source_task_errors=total('source_task_error'))
        if rows[0]['stratum'] != 'output':
            bucket['false_positives'] = sum(r['source']=='A' and r['task']=='R' for r in rows)
            bucket['false_negatives'] = sum(r['source']=='R' and r['task']=='A' for r in rows)
            bucket['uses37'] = sum(int(r['uses37'])>0 for r in rows)
        for name in ['prototype', 'book']:
            bucket[name] = dict(total_views=total(name+'_views'), total_micro=total(name+'_micro'),
                                max_micro=max(int(r[name+'_micro']) for r in rows),
                                task_errors=total(name+'_task_error'), trace_errors=total(name+'_trace_error'))
        out[key] = bucket
    return (json.dumps(out, indent=2)+'\n').encode()


def encode(records):
    raw = io.StringIO(newline='')
    w = csv.DictWriter(raw, fieldnames=list(records[0]), delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(records)
    return raw.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar', type=Path)
    parser.add_argument('--inputs', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.write and not args.jar:
        parser.error('Regeneration requires --jar')
    if args.jar:
        with TemporaryDirectory() as work:
            records = list(measure(Path(work), args.jar.resolve(), args.inputs))
        for name, content in [('cases.tsv', encode(records)), ('summary.json', summary(records))]:
            if args.write:
                (HERE/name).write_bytes(content)
            assert (HERE/name).read_bytes() == content
    with (HERE/'cases.tsv').open(encoding='utf8', newline='') as f:
        records = list(csv.DictReader(f,delimiter='\t'))
    assert len({r['case'] for r in records}) == len(records) == 4221
    assert summary(records) == (HERE/'summary.json').read_bytes()
    print('Verified', len(records), 'program-input pairs against summary.json.')


if __name__ == '__main__':
    main()
