"""Parametric certificate for III-225 on 0^n. Read zeros.md before extending."""
from collections import Counter
from itertools import combinations
from xml.etree import ElementTree as ET

import argparse
from pathlib import Path
from urllib.request import urlopen

from check import ORIGINAL, XML_SHA, digest, encode, xml_interpreter

BLANK = "_"
PREFIX = encode("")
assert len(PREFIX) == 45


def parse(raw):
    assert digest(raw) == XML_SHA
    a = ET.fromstring(raw).find("automaton")
    assert [x.get("id") for x in a.findall("block") if x.find("initial") is not None] == ["0"]
    assert [x.get("id") for x in a.findall("block") if x.find("final") is not None] == ["20"]
    rules = {}
    for i, tr in enumerate(a.findall("transition"), 1):
        def vec(tag):
            return tuple(tr.find(f"{tag}[@tape='{k}']").text or BLANK for k in range(1, 5))
        rules[i] = (int(tr.findtext("from")), vec("read"), vec("write"),
                    vec("move"), int(tr.findtext("to")))
    assert len(rules) == 89
    for a, b in combinations(rules.values(), 2):
        if a[0] == b[0]:
            assert any(x != y and "~" not in (x, y) for x, y in zip(a[1], b[1]))
    return rules


# A stack starts at the nearest cell. A pair (word, variable) is word^variable.
# Only explicit, fixed cells may be popped. Empty stacks denote infinite blanks.
def pop(stack):
    if not stack:
        return BLANK
    if isinstance(stack[0], tuple):
        # (ab)^k a = a (ba)^k for any k, including zero.
        word, variable = stack[0]
        assert len(stack) >= 2 and stack[1] == word[0], stack
        stack[:2] = [word[0], (word[1:] + word[0], variable)]
    c = stack.pop(0)
    assert c in {"0", "1", "x", "_"}
    return c


def push(stack, item):
    if stack or item != BLANK:
        stack.insert(0, item)


class Tape:
    def __init__(self, left, right):
        self.side = "R"  # side containing the current cell
        self.stacks = {"L": left.copy(), "R": right.copy()}

    def face(self, side):
        if side != self.side:
            push(self.stacks[side], pop(self.stacks[self.side]))
            self.side = side
        return self.stacks[side], self.stacks["R" if side == "L" else "L"]

    def ordinary(self, read, write, direction):
        if direction == "S" and read == write == "~":
            return
        src, dst = self.face(self.side if direction == "S" else direction)
        old = pop(src)
        assert read in (old, "~"), (read, old, src, dst)
        push(src if direction == "S" else dst, old if write == "~" else write)

    def repeat(self, reads, writes, directions, variable):
        # One full loop moves uniformly on this tape or leaves it unchanged.
        assert len(set(directions)) == 1
        direction = directions[0]
        if direction == "S":
            assert reads == writes
            if set(reads) != {"~"}:
                assert len(set(reads)) == 1
                self.ordinary(reads[0], writes[0], "S")
            return
        assert "~" not in writes
        src, dst = self.face(direction)
        if src:
            assert src[0] == (reads, variable), (reads, variable, src)
            src.pop(0)
        else:
            assert set(reads) <= {BLANK, "~"}
        if dst or set(writes) != {BLANK}:
            push(dst, (writes[::-1], variable))

    def expect(self, left, right):
        r, l = self.face("R")
        def normal(stack):
            s = stack.copy()
            # Commute (ab)^k a rightwards to a (ba)^k.
            for i in range(len(s)-1):
                if isinstance(s[i], tuple):
                    word, variable = s[i]
                    if s[i+1] == word[0]:
                        s[i:i+2] = [word[0], (word[1:] + word[0], variable)]
            return s
        assert normal(l) == normal(left) and normal(r) == normal(right), (l, left, r, right)


class PathCheck:
    def __init__(self, control, tapes):
        self.q = control
        self.tapes = tapes
        self.cost = Counter()

    def step(self, *ids):
        for i in ids:
            source, read, write, move, dest = RULES[i]
            assert self.q == source and source != 20, (i, self.q, source)
            for tape, r, w, d in zip(self.tapes, read, write, move, strict=True):
                tape.ordinary(r, w, d)
            self.q = dest
            self.cost["constant"] += 1

    def loop(self, variable, *ids):
        q = self.q
        for i in ids:
            assert RULES[i][0] == q and q != 20
            q = RULES[i][-1]
        assert q == self.q
        for j, tape in enumerate(self.tapes):
            def word(f):
                return "".join(RULES[i][f][j] for i in ids)
            tape.repeat(word(1), word(2), word(3), variable)
        self.cost[variable] += len(ids)


def initialize():
    # v = n - 1 >= 0. Copy 0(10)^v, then rewind both tapes.
    inp = list(PREFIX + "0") + [("10", "v")]
    u = PathCheck(0, [Tape([], inp)] + [Tape([], []) for _ in range(3)])
    for c in PREFIX:
        u.step({(0,"0"):60, (0,"1"):88, (1,"0"):89, (1,"1"):6,
                (3,"0"):42, (3,"1"):58}[u.q,c])
    u.step(62)
    u.loop("v", 14, 62)
    u.step(70)
    u.loop("v", 12, 13)
    u.step(12)
    for c in reversed(PREFIX):
        u.step(12 if c == "0" else 13)
    u.loop("v", 47, 50)
    u.step(47, 30, 64, 66)
    assert u.q == 7
    u.tapes[0].expect([], inp)
    u.tapes[1].expect([], ["0", ("10", "v")])
    u.tapes[2].expect([], ["0"])
    u.tapes[3].expect([], [])
    assert u.cost == {"constant": 97, "v": 6}
    return u.cost


def iteration(first, last):
    # i = 0 or p+1 zeros processed. Remaining AFTER the current zero = 0 or r+1.
    # The atom beta abbreviates a completely opaque left tail, never inspected.
    left = [] if first else ["1", "0", ("10", "p")]
    right = ["0"] if last else ["0", "1", "0", ("10", "r")]
    t3 = Tape([], ["0"]) if first else Tape(["_", "beta"], ["0", "0"])
    t1 = list(PREFIX) + ["opaque"]
    u = PathCheck(7, [Tape([], t1), Tape(left, right), t3, Tape([], [])])
    if first:
        u.step(86, 81)
    else:
        u.step(86, 63, 59, 9, 8, 9, 8, 9, 8, 59, 9, 8, 59, 9, 41, 87,
               18, 67, 26, 76, 86, 86, 81)
    u.step(7, 5 if last else 19, 49, 79 if first else 68)
    if not first:
        u.step(51)
        u.loop("p", 52, 51)
    u.step(78)
    if not first:
        u.loop("p", 21, 11)
        u.step(21)
    u.step(22, 20, 37)
    if last:
        u.step(4)
    else:
        u.step(44, 21)
        u.loop("r", 11, 21)
    u.step(55)
    if not last:
        u.loop("r", 3, 45)
        u.step(3, 46)
    u.step(3, 46)
    if not first:
        u.step(3)
        u.loop("p", 45, 3)
    u.step(35)
    if not last:
        u.loop("r", 31, 75)
        u.step(31, 75)
    u.step(31, 82)
    if not first:
        u.step(31)
        u.loop("p", 75, 31)
    u.step(10)
    if first:
        u.step(83)
    else:
        u.step(29)
        u.loop("p", 40, 39)
        u.step(77)
    if not first:
        u.loop("p", 69, 71)
        u.step(69)
    u.step(33, 69)
    if not last:
        u.step(71, 69)
        u.loop("r", 71, 69)
    u.step(34, 25, 56, 32, 32, 28, 73, 57)
    assert u.q == 18
    u.tapes[1].expect(left, right)
    u.tapes[3].expect([], [])
    u.step(36)
    if last:
        u.step(72)
        assert u.q == 20
    else:
        u.step(61)
        for c in reversed(PREFIX[:11 if first else 25]):
            u.step(16 if c == "0" else 15)
        u.step(65, 18, 67, 26, 76)
        assert u.q == 7
        u.tapes[0].expect([], t1)
        u.tapes[1].expect(["1", "0"] + left, ["0", ("10", "r")])
        u.tapes[2].expect([] if first else ["_", "0", "_", "beta"], ["0", "0"])
        u.tapes[3].expect([], [])
    return u.cost


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--original", type=Path)
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError("Run without -O")
    if args.original:
        raw = args.original.read_bytes()
    else:
        with urlopen(ORIGINAL, timeout=30) as response:
            raw = response.read()
    RULES = parse(raw)
    phases = [initialize(), iteration(True, True), iteration(True, False),
              iteration(False, False), iteration(False, True)]
    assert phases == [
        {"constant": 97, "v": 6}, {"constant": 31},
        {"constant": 54, "r": 8}, {"constant": 95, "p": 12, "r": 8},
        {"constant": 58, "p": 12},
    ]
    for name, phase in zip(["init", "singleton", "first", "interior", "last"], phases):
        print(name, dict(phase))
    run = xml_interpreter(raw)
    for n in range(1, 29):
        total = 128 if n == 1 else 10*n*n + 71*n + 33
        assert run(encode("0"*n)) == ["A", "20", "F5", str(total)]
    print("Verified the symbolic phases and concrete XML counts for n = 1..28.")
