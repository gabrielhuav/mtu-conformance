"""Compare two verdict columns against fixed task and source references."""
import argparse
import csv
import json
from pathlib import Path

COLUMNS = ("case", "task", "source", "old", "new")
BINARY = {"A", "R"}
OBSERVED_OR_MISSING = BINARY | {"NA"}


def read_csv(path):
    """Reject ambiguous encodings rather than silently dropping observations."""
    result = []
    ids = set()
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if tuple(next(reader, [])) != COLUMNS:
            raise ValueError("expected header " + ",".join(COLUMNS))
        for cells in reader:
            line = reader.line_num
            if len(cells) != len(COLUMNS):
                raise ValueError(f"line {line}: expected exactly five cells")
            row = dict(zip(COLUMNS, cells))
            key = row["case"]
            if not key or key.strip() != key or not key.isprintable():
                raise ValueError(f"line {line}: empty, padded or nonprinting case ID")
            if key in ids:
                raise ValueError(f"line {line}: duplicate case ID {key!r}")
            ids.add(key)
            for col in COLUMNS[1:]:
                allowed = BINARY if col in ("task", "source") else OBSERVED_OR_MISSING
                if row[col] not in allowed:
                    raise ValueError(f"line {line}: {col} must be one of {sorted(allowed)}")
            result.append(row)
    if not result:
        raise ValueError("the input needs at least one case")
    return result


def evaluate(rows):
    """Return a report and either a masked table or None. Rows must be validated."""
    n = len(rows)
    coverage = {"both": 0, "old_only": 0, "new_only": 0, "neither": 0}
    pairs = {"old": {"sim": 0, "task": 0}, "new": {"sim": 0, "task": 0}}
    groups = {"G": [0, 0], "C": [0, 0]}
    shared, sim_only, loss_only = [], [], []
    for index, row in enumerate(rows):
        m, t = row["source"], row["task"]
        u, v = row["old"], row["new"]
        if u != "NA" and v != "NA":
            coverage["both"] += 1
            for side in pairs:
                pairs[side]["sim"] += int(row[side] != m)
                pairs[side]["task"] += int(row[side] != t)
        elif u != "NA":
            coverage["old_only"] += 1
        elif v != "NA":
            coverage["new_only"] += 1
        else:
            coverage["neither"] += 1

        # Source gain is baseline error minus candidate error.
        bounds = groups["G" if t == m else "C"]
        for side, sign in (("old", 1), ("new", -1)):
            verdict = row[side]
            if verdict == "NA":
                bounds[0] += min(sign, 0)
                bounds[1] += max(sign, 0)
                continue
            delta = sign * int(verdict != m)
            bounds[0] += delta
            bounds[1] += delta
            # Which lower bounds rise when we reveal this cell instead of hiding it?
            improves_sim = (verdict != m) if side == "old" else (verdict == m)
            worsens_task = (verdict == t) if side == "old" else (verdict != t)
            if improves_sim and worsens_task:
                shared.append((index, side))
            elif improves_sim:
                sim_only.append((index, side))
            elif worsens_task:
                loss_only.append((index, side))

    gl, gh = groups["G"]
    cl, ch = groups["C"]
    s = [gl + cl, gh + ch]
    h = [gl - ch, gh - cl]

    def joint(k):
        if min(s[0], h[0]) >= k:
            return "all"
        if gh >= k + max(0, cl, -ch):
            return "some"
        return "none"

    complete = {"n": coverage["both"], "errors": pairs if coverage["both"] else None}
    for name, key in (("sim", "S"), ("task", "H")):
        complete[key] = pairs["old"][name] - pairs["new"][name] if coverage["both"] else None

    # Certify S >= 1 and H <= -1 against every binary completion.
    forced = s[0] >= 1 and h[1] <= -1
    minimum = None
    mask = None
    if forced:
        need = n + 1
        common = min(need, len(shared))
        extra = need - common
        if extra > min(len(sim_only), len(loss_only)):
            raise ArithmeticError("inconsistent credit and gain bounds")
        minimum = common + 2 * extra
        mask = [dict(row, old="NA", new="NA") for row in rows]
        for index, side in shared[:common] + sim_only[:extra] + loss_only[:extra]:
            mask[index][side] = rows[index][side]

    return {
        "n": n,
        "coverage": coverage,
        "complete_pairs": complete,
        "bounds": {**groups, "S": s, "H": h},
        "joint": {"weak": joint(0), "strict": joint(1)},
        "tradeoff": {
            "forced": forced,
            "available_cells": 2 * coverage["both"] + coverage["old_only"] + coverage["new_only"],
            "shared": len(shared), "simulation_only": len(sim_only), "task_loss_only": len(loss_only),
            "minimum_cells": minimum,
            "file": "certificate.csv" if forced else None,
        },
    }, mask


def audit(path, out):
    report, mask = evaluate(read_csv(path))
    out.mkdir(parents=True, exist_ok=False)
    if mask is not None:
        with (out / "certificate.csv").open("x", encoding="utf-8", newline="") as fp:
            writer = csv.DictWriter(fp, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(mask)
    with (out / "summary.json").open("x", encoding="utf-8", newline="\n") as fp:
        json.dump(report, fp, indent=2)
        fp.write("\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="UTF-8 CSV with header case,task,source,old,new")
    parser.add_argument("--out", required=True, type=Path, help="new output directory")
    args = parser.parse_args()
    try:
        report = audit(args.csv, args.out)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(args.out / "summary.json")
    if report["tradeoff"]["forced"]:
        print(args.out / "certificate.csv")


if __name__ == "__main__":
    main()
