"""Offline recount of the IST 3.1 observations. Requires Python 3.12, stdlib only."""
import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path
import random
import statistics

P = "v2experiment/prototype/results"
U = "v2experiment/unary/external"
T = "v3experiment/transfer"
M = "v3experiment/mechanism"
C = "v3experiment/context"
FIELDS = "control steps micro T1 h1 T2 h2 T3 h3 T4 h4".split()
VERDICTS = {"A", "R"}
OUTCOMES = ["Stalled", "Action limit", "Different verdict",
            "Same verdict, other fields differ", "All fields equal"]
GROUPS = ["Eligible", "Malformed", "Other"]
EDIT = "erase_095"
SEED, DRAWS = 20261229, 10_000


def require(ok, location):
    if not ok:
        raise ValueError(f"Missing or inconsistent evidence at {location}")


def rows(root, folder, name):
    path = root / folder / (name + ".tsv")
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        data = list(reader)
        require(data and len(set(reader.fieldnames)) == len(reader.fieldnames), path)
        require(all(None not in x and None not in x.values() for x in data), path)
        return data


def key(r):
    return r["case"], r["variant"]


def index(data, by=key):
    result = {}
    for row in data:
        k = by(row)
        require(k not in result, ("duplicate", k))
        result[k] = row
    return result


def cases(data):
    return index(data, lambda r: r["case"])


def edits(data):
    return {r["variant"] for r in data}


def activated(data):
    return [r for r in data if r["active"] == "1"]


def prepare(data, clean, flags=None, coverage=None, sites=None, invalid=None):
    """Classify every attempt, keeping physical outcome separate from observability."""
    grid = index(data)
    require(set(grid) == {(case, v) for case in clean for v in edits(data)}, "case/edit matrix")
    measured = index(flags) if flags is not None else None
    if coverage is not None:
        require(coverage.keys() == grid.keys(), "coverage matrix")
    for k, r in grid.items():
        case, v = k
        base = clean[case]
        expected = base.get("end", base.get("raw_end", base.get("ref")))
        end = r.get("raw_end", r["u_end"])
        require(r["ref_end"] == expected and r["ref_steps"] == base["steps"], k)
        require(end in VERDICTS | {"BOUND", "STUCK"} and r["active"] in ("0", "1") and
                (end != "BOUND" or r["u_steps"] == "64"), k)
        on = r["active"] == "1"
        if coverage is not None:
            require(on == (int(coverage[k]["hits"]) > 0) and
                    not r["incident"] and r["counter_disagreements"] == "0", k)
        if sites is not None:
            require(on == (r["site"] in sites[case]["sites"].split(",")), k)
        if not on:
            require(end == expected and r["A"] != "1", k)
        known = expected in VERDICTS
        terminal = end in VERDICTS
        bad = bool(r.get("invalid_at"))
        if bad:
            require(0 <= int(r["invalid_at"]) <= int(r["micro"]), k)
        status = ("INVALID" if bad else end if not terminal else
                  "ref_bound" if not known else "complete")
        require(r["status"] == status and r["u_end"] == ("INVALID" if bad else end), k)
        r["group"] = ("No clean verdict" if not known else "Malformed" if bad
                      else "Eligible" if terminal else "Other")
        if status == "complete":
            scores = [int(r[s]) for s in ("D", "F", "FC", "T", "E", "A")]
            require(scores == sorted(scores) and set(scores) <= {0, 1}, k)
            require(scores[0] == (end != expected) and
                    scores[2] == bool(scores[1] or r["u_steps"] != r["ref_steps"]) and
                    scores[-1] == bool(r["first"]), k)
        else:
            require(all(r[s] == "NA" for s in ("D", "F", "FC", "T", "E", "A")), k)
        if "raw_D" in r:
            require(r["raw_D"] == (str(int(end != expected)) if terminal and known else "NA"), k)
        r["outcome"] = "Unpaired"
        if not (on and known):
            continue
        snap = invalid.pop(k) if invalid is not None and bad and terminal else None
        if not terminal:
            r["outcome"] = OUTCOMES[int(end == "BOUND")]
        elif end != expected:
            r["outcome"] = OUTCOMES[2]
        elif measured is None:
            r["outcome"] = "Same verdict (no physical comparison)"
        else:
            row = measured.pop(k)
            require(all(row[f] in ("0", "1") for f in FIELDS), k)
            diff = {f for f in FIELDS if row[f] == "0"}
            for field, edited in [("steps", "u_steps"), ("micro", "micro"), ("control", "control")]:
                if field in base:
                    require((field in diff) == (base[field] != r[edited]), (k, field))
            if snap:
                for t in ("2", "3"):
                    a = base["T"+t].split(":")
                    b = snap["exit_T"+t].split(":")
                    for f, x, y in zip(("h"+t, "T"+t), a, b, strict=True):
                        require((f in diff) == (x != y), (k, f))
            r["diff"] = diff
            r["outcome"] = OUTCOMES[3 if diff else 4]
    require(not measured and not invalid, "unmatched endpoint records")
    return grid


def matrix(data):
    counts = Counter((r["outcome"], r["group"]) for r in data)
    result = []
    for name in OUTCOMES:
        cells = {g: counts[name, g] for g in GROUPS}
        result.append({"Physical outcome": name, **cells, "Total": sum(cells.values())})
    totals = {g: sum(x[g] for x in result) for g in GROUPS + ["Total"]}
    require(totals["Total"] == len(data), "outcome matrix")
    return result + [{"Physical outcome": "Total", **totals}]


def usable(data):
    return [r for r in activated(data) if r["ref_end"] in VERDICTS]


def policies(panel, data):
    base = usable(data)
    for i, label in enumerate(("paired_exits", "include_stalls", "include_stalls_and_limits")):
        considered = [r for r in base if r["outcome"] in OUTCOMES[2:] + OUTCOMES[:i]]
        hits = [r for r in considered if r["outcome"] != OUTCOMES[4]]
        yield dict(panel=panel, policy=label, active=len(activated(data)),
                   excluded_no_clean_verdict=len(activated(data))-len(base),
                   considered=len(considered), considered_edits=len(edits(considered)),
                   alerts=len(hits), alert_edits=len(edits(hits)),
                   malformed_considered=sum(x["group"] == "Malformed" for x in considered),
                   malformed_alerts=sum(x["group"] == "Malformed" for x in hits),
                   unseen_active_edits=" ".join(sorted(edits(base) - edits(hits))))


def endpoint_stats(data):
    base = usable(data)
    same = [r for r in base if "diff" in r]
    equal = [r for r in same if not r["diff"]]
    def field_group(diff):
        return {frozenset(): "neither", frozenset(["micro"]): "count_only",
                frozenset(["T2"]): "tape_only", frozenset(["micro", "T2"]): "both"}[
                    frozenset(diff & {"T2", "micro"})]
    return dict(paired_exits=sum(r["outcome"] in OUTCOMES[2:] for r in base),
                same_verdict=len(same), equal=len(equal),
                equal_by_edit=Counter(x["variant"] for x in equal),
                equal_by_task=Counter(x["program"] for x in equal),
                equal_malformed=sum(x["status"] == "INVALID" for x in equal),
                same_verdict_fields=Counter(field_group(x["diff"]) for x in same),
                reduced_disagreements=[key(x) for x in same if x["diff"]
                                       and not x["diff"] & {"T2", "micro"}])


def summarize(data, detail=True):
    active = activated(data)
    ok = [x for x in active if x["group"] == "Eligible"]
    scores = {s: [r for r in ok if r[s] == "1"] for s in ("D", "F", "FC", "A")}
    misses = [r for r in scores["A"] if r["FC"] == "0"]
    excluded = [r for r in active if r["ref_end"] not in VERDICTS]
    result = dict(attempts=len(data), active=len(active), inactive=len(data)-len(active),
                  activated_edits=len(edits(active)), eligible=len(ok),
                  eligible_inputs=len(cases_by_id(ok)), eligible_edits=len(edits(ok)),
                  excluded_edits=sorted(edits(active)-edits(ok)),
                  active_status=Counter(x["status"] for x in active),
                  all_active_outcomes=Counter(x["outcome"] for x in active),
                  groups=Counter(x["group"] for x in active),
                  no_clean_verdict=Counter(x["case"] for x in excluded),
                  excluded_raw_end=Counter(x["raw_end"] for x in excluded),
                  excluded_status=Counter(x["status"] for x in excluded),
                  invalid_at_end=sum(x["status"] == "INVALID" and x["invalid_at"] == x["micro"]
                                     for x in active),
                  divergent_bound_prefix=sum(x["outcome"] == "Action limit" and
                                             x["prefix_diff"] == "1" for x in active),
                  scores={s: len(v) for s, v in scores.items()},
                  detected_edits={s: sorted(edits(v)) for s, v in scores.items()},
                  FC_over_A=len(scores["FC"])/len(scores["A"]) if scores["A"] else None,
                  FC_misses=Counter(r["variant"] for r in misses),
                  misses_at_initialization=sum(r["first"] == "0" for r in misses))
    if detail:
        groups = defaultdict(list)
        for row in data:
            groups[row["variant"]].append(row)
        result["by_edit"] = {k: summarize(v, False) for k, v in groups.items()}
        if "raw_end" in data[0]:
            for variant, batch in groups.items():
                result["by_edit"][variant]["policies"] = {
                    x["policy"]: {"considered": x["considered"], "alerts": x["alerts"]}
                    for x in policies(variant, batch)}
        result["leave_one_eligible_edit_out"] = {}
        for variant in edits(ok):
            retained = [r for r in scores["A"] if r["variant"] != variant]
            n = sum(x["FC"] == "1" for x in retained)
            result["leave_one_eligible_edit_out"][variant] = dict(
                A=len(retained), FC=n, ratio=n/len(retained) if retained else None)
    return result


def cases_by_id(data):
    return {r["case"] for r in data}


def bootstrap(manifest, panels):
    """Sample the same clusters on each panel, including zero-eligible cases."""
    rng = random.Random(SEED)
    vectors = {}
    for panel, data in panels.items():
        counts = defaultdict(Counter)
        for x in activated(data):
            if x["group"] == "Eligible":
                counts[x["case"]].update({s: int(x[s]) for s in ("F", "FC", "A")})
        vectors[panel] = [(counts[c]["F"], counts[c]["FC"], counts[c]["A"]) for c in manifest]
    samples = {p: {"F": [], "FC": []} for p in panels}
    for _ in range(DRAWS):
        ids = rng.choices(range(len(manifest)), k=len(manifest))
        for panel, vec in vectors.items():
            f, fc, a = map(sum, zip(*(vec[i] for i in ids)))
            if a:
                samples[panel]["F"].append(f/a)
                samples[panel]["FC"].append(fc/a)
    output = dict(seed=SEED, draws=DRAWS, clusters=len(manifest))
    for p, series in samples.items():
        output[p] = {"undefined": DRAWS-len(series["FC"])}
        for name, sample in series.items():
            q = statistics.quantiles(sample, n=40, method="inclusive")
            output[p][name+"_over_A"] = [q[0], q[-1]]
    return output

def tape(snapshot):
    h, text = snapshot.split(":")
    require(0 <= int(h) < len(text), snapshot)
    return int(h), text


def malformed(snapshot):
    blocks = tape(snapshot)[1].strip("_").split("1")
    return any(b not in {"0", "00", "000", "0000"} for b in blocks)


def restore(b):
    def snapshot(text):
        return b["head"] + ":" + "_"*int(b["left"]) + text + "_"*int(b["right"])
    return (int(b["micro"]), snapshot(b["clean"]),
            snapshot(b["clean"] if b["edited"] == "=" else b["edited"]))


def traces(root, clean, primary, invalid, controls, transfer):
    frames, exits = {}, {}
    for r in rows(root, M, "boundaries"):
        c, i = r["case"], int(r["step"])
        if r["state"] == "ACEPTA":
            require(c not in exits and r["step"] == clean[c]["steps"], c)
            exits[c] = restore(r)
        else:
            require((c, i) not in frames and r["state"] == ("C7" if i else "C1"), c)
            frames[c, i] = restore(r)
    require(exits.keys() == clean.keys() and
            set(frames) == {(c, i) for c, x in clean.items() for i in range(int(x["steps"])+1)},
            "primary boundaries")
    stats = {"primary": Counter(), "transfer": Counter()}
    for c, base in clean.items():
        k = c, EDIT
        r = primary[k]
        end, a, b = exits[c]
        require(str(end) == base["micro"] == r["micro"] and a == base["T2"] and
                (a, b) == frames[c, int(base["steps"])][1:], k)
        if r["active"] == "1":
            require(invalid[k]["exit_T2"] == b and (a != b) == ("T2" in r["diff"]), k)
    log = defaultdict(dict)
    for row in rows(root, T, "snapshots"):
        i = int(row["step"])
        require(i not in log[key(row)], key(row))
        log[key(row)][i] = (int(row["micro"]), row["T2"])
    for (c, v), batch in log.items():
        r = controls[c] if v == "clean" else transfer[c, v]
        require(set(batch) == set(range(int(r["inspected"]))), (c, v))
        bad = [i for i in sorted(batch) if malformed(batch[i][1])]
        require(len(bad) == int(r["grammar_bad"]) and
                r["first_bad"] == (str(bad[0]) if bad else "NA"), (c, v))
    require(set(log) == {(c, v) for c in controls for v in ("clean", EDIT, "erase_007")},
            "targeted snapshot grid")
    for c in controls:
        for i in range(int(controls[c]["steps"])+1):
            t, a = log[c, "clean"][i]
            u, b = log[c, EDIT][i]
            require(t == u and (c, i) not in frames, (c, i))
            frames[c, i] = t, a, b
    gaps = set()
    paired = {**primary, **transfer}
    for (c, i), (t, a, b) in frames.items():
        data = stats["primary" if c in clean else "transfer"]
        data["clean_boundaries"] += 1
        data["clean_violations"] += int(malformed(a))
        require(not malformed(a) and (malformed(b) == (a != b)), (c, i))
        if i:
            require(frames[c, i-1][0] < t, (c, i))
        if a != b:
            gaps.add((c, i))
            data["gaps"] += 1
            data["with_next_action"] += int((c, i+1) in frames)
            data["last_action_gaps"] += int((c, i+1) not in frames)
            data["gap_on_next_action"] += int((c, i+1) in frames and
                                               malformed(frames[c, i+1][2]))
    for c in set(clean) | set(controls):
        record = paired[c, EDIT]
        bad = sorted(i for case, i in gaps if c == case)
        require(bool(bad) == (record["active"] == "1"), c)
        if bad:
            data = stats["primary" if c in clean else "transfer"]
            data["flagged_runs"] += 1
            data["equal_exit_flagged"] += int(record["outcome"] == OUTCOMES[4])
            t, a, b = frames[c, bad[0]]
            require((str(t), str(bad[0])) == (record["invalid_at"], record["invalid_step"]), c)
            if c in clean:
                require(invalid[c, EDIT]["invalid_T2"] == b, c)
    return frames, exits, gaps, stats


def context(root, frames, gaps, primary, transfer):
    episodes = index(rows(root, M, "episodes"), lambda r: (r["case"], int(r["step"])))
    require(set(episodes) == {(c, i) for c, i in gaps if (c, EDIT) in primary}, "episodes")
    reports = {}
    for panel in ("primary", "transfer"):
        for build in ("clean", "edit"):
            reports[panel+"_"+build] = dict.fromkeys(("45_left", "45_interior", "47_interior",
                                                       "110_interior", "112_interior"), 0)
    contacts, split = {}, Counter()
    for kind in ("returns", "reads"):
        found = set()
        for r in rows(root, C, kind):
            c, i = r["case"], int(r["step"])
            step = i + int(kind == "returns")
            k = c, step
            panel = "primary" if (c, EDIT) in primary else "transfer"
            run = (primary if panel == "primary" else transfer)[c, EDIT]
            t, h, lo, hi = (int(r[f]) for f in ("micro", "h", "lo", "hi"))
            require(k not in found and frames[c, i][0] < t < frames[c, i+1][0], (kind, k))
            found.add(k)
            contacts[kind, c, step] = r
            for mode, snapshot in zip(("clean", "edit"), frames[k][1:], strict=True):
                pos, buf = tape(snapshot)
                if kind == "reads" and pos == 0:
                    pos, buf = 1, "_" + buf
                require(pos == h+1 and 0 <= h < len(buf) and
                        lo == len(buf)-len(buf.lstrip("_")) and hi == len(buf.rstrip("_"))-1, k)
                row, symbol = r[mode+"_row"], r[mode+"_read"]
                branch = {"45": "_", "47": "1"} if kind == "reads" else {"110": "_", "112": "1"}
                require(buf[h] == symbol == branch[row], k)
                side = "left" if h == lo-1 else "interior"
                require(side == "left" or lo < h < hi, k)
                reports[panel+"_"+mode][row+"_"+side] += 1
                if kind == "returns":
                    require(hi == h+3 and buf[h+1:hi+1] == "000", k)
            if kind == "returns":
                require((r["clean_row"], r["edit_row"]) == ("112", "110"), k)
                a, b = [tape(s)[1] for s in frames[k][1:]]
                require(a[:h]+"_"+a[h+1:] == b, k)
                if k in episodes:
                    e = episodes[k]
                    require(e["boundary"] == str(frames[k][0]) and e["revisit110"] == str(t) and
                            frames[c, i][0] < int(e["omit95"]) < t and
                            (e["h95"], e["x95"]) == (r["h"], r["x"]), k)
            elif k in gaps:
                other = contacts["returns", c, step]
                require((other["h"], other["x"]) == (r["h"], r["x"]) and
                        (r["clean_row"], r["edit_row"]) == ("47", "45"), k)
                split[panel+"_"+run["outcome"]] += 1
                if k in episodes:
                    e = episodes[k]
                    times = [int(e[s]) for s in ("mark45", "copy54", "clear63", "load67", "write72")]
                    require(t == times[0] and times == sorted(set(times)) and
                            times[-1] < frames[c, i+1][0] and int(e["x72"]) < int(e["x95"]), k)
        require(found == (gaps if kind == "returns" else
                          {(c, i) for c, i in frames if (c, i+1) in frames}), kind)
    return reports, split, contacts, episodes


def figure(root, manifest, frames, exits, contacts, episodes, primary):
    example = rows(root, M, "example")
    c, = cases_by_id(example)
    sample = index(example, lambda x: int(x["micro"]))
    e = min((v for k, v in episodes.items() if k[0] == c), key=lambda x: int(x["step"]))
    i = int(e["step"])
    for label, xml in zip(("omit95", "revisit110", "mark45", "copy54", "clear63", "load67", "write72"),
                          ("95", "110", "45", "54", "63", "67", "72"), strict=True):
        require(sample[int(e[label])]["row"] == xml, label)
    for t, r in sample.items():
        require((r["clean"] == r["edited"]) == (r["equal"] == "1"), t)
        if r["state"] in ("C1", "C7", "ACEPTA"):
            boundary = exits[c] if r["state"] == "ACEPTA" else frames[c, int(r["step"])]
            require(boundary == (t, r["clean"], r["edited"]), t)
    for kind in ("returns", "reads"):
        read = contacts[kind, c, i]
        point = sample[int(read["micro"])]
        require((point["clean_row"], point["row"], point["h"], point["x"]) ==
                (read["clean_row"], read["edit_row"], read["h"], read["x"]), kind)
    result = []
    for event, t, col, pos, symbol in [
        ("Present", e["boundary"], "clean", e["h95"], "1"),
        ("Missing", e["boundary"], "edited", e["h95"], "_"),
        ("Marker", e["mark45"], "both", e["h95"], "x"),
        ("Rewritten", e["write72"], "both", e["h72"], "1"),
        ("Boundary", frames[c, i+1][0], "both", e["h72"], "1")]:
        r = sample[int(t)]
        require(col != "both" or r["clean"] == r["edited"], t)
        h, buf = tape(r["clean" if col == "clean" else "edited"])
        require(buf[int(pos)] == symbol, (event, t))
        result.append(dict(case=c, input=manifest[c]["word"], event=event, run=col,
                           completed_actions=r["step"], micro=t, head=h, T2=buf,
                           highlight_index=pos, symbol=symbol, clean_row=r["clean_row"],
                           edited_row=r["row"]))
    final = sample[exits[c][0]]
    require(final["state"] == "ACEPTA" and primary[c, EDIT]["outcome"] == OUTCOMES[4], c)
    return result, dict(case=c, input=manifest[c]["word"], actions=int(final["step"]),
                        physical_steps=int(final["micro"]), state=final["state"])


def recount(root):
    manifest = cases(rows(root, "v2experiment", "programs"))
    control_p = cases(rows(root, P, "baseline"))
    control_u = cases(rows(root, U, "clean_exits"))
    control_t = cases(rows(root, T, "clean"))
    base = index(rows(root, U, "baseline"), lambda x: (x["case"], x["model"]))
    sites = {c: base[c, "rico"] for c in manifest}
    require(manifest.keys() == control_p.keys() == control_u.keys(), "primary manifest")
    for c, m in manifest.items():
        for tag, ctrl in (("trace", control_p), ("rico", control_u)):
            b = base[c, tag]
            require(b["agrees"] == "1" and b["reference"] == b["end"] == "A" and
                    b["micro"] == ctrl[c]["micro"] and ctrl[c]["steps"] == m["steps"] and
                    int(b["views"]) == 1+int(m["steps"]), (c, tag))
    for c, x in control_t.items():
        require(x["ref"] == x["prototype"] == x["rico"] and x["admitted"] == "1", c)
    p, u = rows(root, P, "pairs"), rows(root, U, "pairs")
    prepare(p, control_p, coverage=index(rows(root, P, "coverage")))
    invalid = index(rows(root, U, "invalid_exits"))
    primary = prepare(u, control_u, rows(root, U, "physical"), sites=sites, invalid=invalid.copy())
    targeted, later = rows(root, T, "pairs"), rows(root, T, "extra")
    prepare(targeted, control_t, rows(root, T, "physical"))
    prepare(later, control_t, rows(root, T, "comparisons"))
    t = targeted + later
    transfer = index(t)
    require(edits(t) == edits(u), "transfer edits")
    site_map = {}
    activity = {}
    for r in u + t:
        require(site_map.setdefault(r["variant"], r["site"]) == r["site"], key(r))
        require(activity.setdefault((r["case"], r["site"]), r["active"]) == r["active"], key(r))
    frames, exits, gaps, grammar = traces(root, control_u, primary, invalid, control_t, transfer)
    s1, split, contacts, episodes = context(root, frames, gaps, primary, transfer)
    fig, witness = figure(root, manifest, frames, exits, contacts, episodes, primary)
    lengths = [int(x["steps"]) for x in manifest.values()]
    stats = dict(primary_programs=len(manifest), primary_actions_range=[min(lengths), max(lengths)],
                 reference_views_per_interpreter=sum(
                 int(x["steps"])+1 for x in manifest.values()), primary_attempts=len(p)+len(u),
                 transducer_inputs=len(control_t), transducer_tasks=len({x["program"] for x in t}),
                 prototype=summarize(p), unary=summarize(u), transfer=summarize(t),
                 bootstrap=bootstrap(manifest, {"prototype": p, "unary": u}),
                 figure1=witness, grammar=grammar, S1=s1, interior_45_by_outcome=split,
                 transfer_matrix_clean_verdict=matrix(usable(t)),
                 regression={name: endpoint_stats(data) for name, data in
                             (("unary", u), ("transfer", t), ("targeted", targeted), ("later", later))})
    policy = list(policies("unary", u)) + list(policies("transfer", t))
    return stats, {"table1": matrix(activated(u)), "policies": policy, "figure1": fig}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Directory containing v2experiment/ and v3experiment/")
    parser.add_argument("--out", required=True, type=Path, help="Output directory")
    args = parser.parse_args()
    summary, tables = recount(args.root)
    args.out.mkdir(exist_ok=True, parents=True)
    for name, data in tables.items():
        with (args.out / (name+".csv")).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    (args.out/"summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True)+"\n",
                                        encoding="utf-8", newline="\n")
    print(f"Wrote {', '.join(k+'.csv' for k in tables)} and summary.json to {args.out}")


if __name__ == "__main__":
    main()
