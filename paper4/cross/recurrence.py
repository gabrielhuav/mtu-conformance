"""Validate the post hoc counting argument for palindrome2 in its source syntax."""
from collections import Counter
from functools import cache
from itertools import product
import argparse
import csv
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from source_case import palindrome as native


def predicted(word):
    """Zero-based indices. Unmodified source semantics under exact-first lookup."""
    while len(word) >= 2:
        if word[0] != word[-1]:
            return False
        n = len(word)
        if n <= 3:
            return True
        if word[-2] == '0':
            if word[1] != '0':
                return False
            word = word[2:-2]
        elif n == 4:
            return True
        else:
            return word[-4] == '1'
    return True


@cache
def counts(n):
    """False positives, false negatives among all binary words of length n."""
    if n < 6:
        return (2 if n == 4 else 0), 0
    fp, fn = counts(n-4)
    restricted_palindromes = 2**((n+1)//2-2)
    return (2**(n-3) - restricted_palindromes + 2*fp,
            restricted_palindromes + 2*fn)


def rows(original, fix, maximum):
    for n in range(maximum+1):
        c = Counter()
        for w in product('01', repeat=n):
            w = ''.join(w)
            a, _ = native.run(original, w)
            b, _ = native.run(fix, w)
            expected = 'A' if w == w[::-1] else 'R'
            assert a == ('A' if predicted(w) else 'R') and b == expected, (w, a, b)
            c[native.classify(a, expected)] += 1
        fp, fn = counts(n)
        assert (fp, fn) == (c['FP'], c['FN'])
        assert c['TP'] + fn == 2**((n+1)//2)
        assert sum(c.values()) == 2**n
        yield n, 2**n, c['TP'], c['TN'], fp, fn, fp+fn, 0


def main():
    if not __debug__:
        sys.exit('Enable assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    original = native.parse(native.load(args.source))
    fix = native.variant(original)
    data = list(rows(original, fix, 14))
    s = io.StringIO(newline='')
    out = csv.writer(s, delimiter='\t', lineterminator='\n')
    out.writerow(['length','words','TP','TN','FP','FN','errors','repair_errors'])
    out.writerows(data)
    target = HERE / 'lengths.tsv'
    if args.write:
        target.write_bytes(s.getvalue().encode())
    assert s.getvalue().encode() == target.read_bytes()
    print('Checked both source tables and the recurrence on', sum(x[1] for x in data), 'words.')


if __name__ == '__main__':
    main()
