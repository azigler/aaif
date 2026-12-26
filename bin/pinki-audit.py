#!/usr/bin/env python3
"""pinki-audit.py -- deterministic, read-only audit of the shared pinki ledger.

Job: the weekly pinki-steward pulse (aaif-eecq) runs this to get the same metrics
every week, so week-over-week deltas mean something. Stdlib only. It never
writes the ledger; the only file it writes is the --json snapshot.

Usage:
  pinki-audit.py [--ledger PATH] [--since ISO] [--cut ISO] [--now ISO] [--json PATH]
                 [--prev PATH] [--chronic-amends N] [--stale-hours N]

Exit codes: 0 ok, 2 ledger missing or unreadable (never an empty result).

A promise with `on` follows pinki's fold: an antecedent that ended cancelled,
released, lapsed, refused or expired makes the dependent "expired" (terminal,
not open, not overdue, own `expired` column); only an owed promise can be
overdue. See dependent_states().

Fixture rows (meta.dir starts with /tmp) are counted, then dropped from every
other metric, including their amend/resolve/assess rows.

Global unresolvable means an owed, nonterminal promise is overdue by more than
--stale-hours (default 72), with no amend or assess event after its current
until by a seat or another non-watchdog observer. Watchdog nudges and terminal
assessments do not count as action. A watchdog-lapsed promise still counts as
open and overdue in pinki's existing fold. Only non-watchdog amends that move
until later count toward --chronic-amends (default 3) and set the sort order.
"""

import argparse
import collections
import json
import os
import re
import statistics
import sys
from datetime import UTC, datetime

DEFAULT_LEDGER = os.path.expanduser("~/.local/state/harness/pinki-ledger.jsonl")
DONE_RE = re.compile(r"\b(done|landed|shipped|kept|complete|returned)\b", re.I)
OUTCOMES = ("satisfied", "cancelled", "released", "lapsed", "refused")
WATCHDOG = {"observer": "expected-gap-watchdog", "amend_writer": "expected-gap-watchdog.sh"}


def parse_ts(s):
    """Parse an ISO-8601 string (Z or offset) to an aware UTC datetime, or None."""
    if not isinstance(s, str) or not s:
        return None
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=UTC)
    return d.astimezone(UTC)


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def norm_text(t):
    t = re.sub(r"[^\w\s]", " ", (t or "").lower())
    return " ".join(t.split())


def share(n, d):
    return round(n / d, 4) if d else 0.0


def med_minutes(deltas):
    return round(statistics.median(deltas), 1) if deltas else None


def load_rows(path, cut=None):
    rows, bad = [], 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            if isinstance(r, dict):
                if cut is not None and (parse_ts(r.get("ts")) or cut) > cut:
                    continue
                rows.append(r)
            else:
                bad += 1
    return rows, bad


FAILED_ENDS = ("cancelled", "released", "lapsed", "refused")


def resolution_of(evs):
    """The first resolve wins; a later `correct` by the same author overrides
    its outcome. Returns (resolve index, resolve row, outcome row)."""
    resolves = [(n, e) for n, e in enumerate(evs) if e.get("type") == "resolve"]
    res_index, res = resolves[0] if resolves else (None, None)
    corrections = [
        e for n, e in enumerate(evs)
        if res is not None and n > res_index and e.get("type") == "correct"
        and e.get("by") == res.get("by")
    ]
    return res_index, res, (corrections[-1] if corrections else res)


def unsuperseded_assessments(assess):
    """Use pinki's observer and timestamp supersedes relation in ledger order."""
    superseded = set()
    for pos, (_, a) in enumerate(assess):
        if a.get("supersedes") is None:
            continue
        for prior, (_, old) in enumerate(assess[:pos]):
            if (prior not in superseded
                    and old.get("observer") == a.get("observer")
                    and old.get("ts") == a["supersedes"]):
                superseded.add(prior)
                break
    return [(n, a) for pos, (n, a) in enumerate(assess) if pos not in superseded]


def dependent_states(promises, by_id):
    """pinki's on-graph fold (state.rs Solver::solve), for UNRESOLVED promises.

    Returns {id: "owed" | "conditional" | "expired"}. Resolved promises are not
    listed: rule 1, a resolution ends the promise whatever its antecedent says.
    Rules, from ~/pinki/src/state.rs:
      - no `on`                          -> owed (561-567)
      - `on` names an id never declared  -> conditional (574-578)
      - cycle                            -> conditional (589-592)
      - antecedent satisfied             -> owed (597)
      - antecedent cancelled/released/lapsed/refused/expired -> expired,
        transitively (601-605)
      - antecedent still open (conditional/owed/overdue), or resolved with an
        outcome pinki cannot read -> conditional (610)
    Antecedents are looked up over EVERY declared promise, so a fixture or an
    out-of-window antecedent still decides its dependent, as it does in pinki.
    """
    resolved = {}
    for i in promises:
        _, res, out = resolution_of(by_id.get(i, []))
        if res is not None:
            resolved[i] = out.get("as")
    memo = {}
    for start in promises:
        stack = [start]
        while stack:
            cur = stack[-1]
            if cur in memo and memo[cur] != "in-progress":
                stack.pop()
                continue
            memo[cur] = "in-progress"
            if cur in resolved:
                memo[cur] = "resolved:" + str(resolved[cur])
                stack.pop()
                continue
            ante = promises[cur].get("on")
            if not ante:
                memo[cur] = "owed"
                stack.pop()
                continue
            if ante not in promises:
                memo[cur] = "conditional"
                stack.pop()
                continue
            a = memo.get(ante)
            if a is None:
                stack.append(ante)
            elif a == "in-progress":
                memo[cur] = "conditional"
                stack.pop()
            else:
                if a == "resolved:satisfied":
                    memo[cur] = "owed"
                elif a == "expired" or (
                    a.startswith("resolved:") and a[9:] in FAILED_ENDS
                ):
                    memo[cur] = "expired"
                else:
                    memo[cur] = "conditional"
                stack.pop()
    return {i: m for i, m in memo.items() if not m.startswith("resolved:")}


def global_lists(info, now, chronic_amends, stale_hours):
    """Build text-free, severity-sorted action lists from live window rows."""
    classes = {name: [] for name in (
        "lapsed", "chronically_extended", "unresolvable", "owed_to_zig"
    )}
    for i, v in info.items():
        p = v["p"]
        until = v["current_until"]
        open_promise = v["res"] is None and v["state"] != "expired"
        overdue_h = (
            max(0.0, (now - until).total_seconds() / 3600)
            if open_promise and v["state"] == "owed" and until else 0.0
        )
        base = {
            "id": i, "by": v["seat"], "to": p.get("to"),
            "outcome_or_state": v["outcome"] if not open_promise else v["state"],
        }
        watchdog_lapses = [
            (n, a) for n, a in unsuperseded_assessments(v["assess"])
            if a.get("observer") == WATCHDOG["observer"]
            and a.get("state") == "violated"
            and (a.get("meta") or {}).get("terminal") == "lapsed"
        ]
        if v["outcome"] == "lapsed" or watchdog_lapses:
            source = "resolve" if v["outcome"] == "lapsed" else "watchdog"
            lapse_index, lapse_event = (
                (v["outcome_index"], v["outcome_event"])
                if source == "resolve" else watchdog_lapses[-1]
            )
            later_outcome = (
                v["outcome"] if source == "watchdog"
                and v["outcome_index"] is not None
                and v["outcome_index"] > lapse_index else None
            )
            classes["lapsed"].append({
                **base, "until": v["current_until_text"],
                "lapse_ts": lapse_event.get("ts"), "lapse_source": source,
                "later_outcome": later_outcome,
            })
        previous = v["until"]
        watchdog_amends = later = earlier = same = 0
        for amend in v["amends"]:
            current = parse_ts(amend.get("until"))
            if (amend.get("meta") or {}).get("writer") == WATCHDOG["amend_writer"]:
                watchdog_amends += 1
            elif previous is None or current is None or current == previous:
                same += 1
            elif current > previous:
                later += 1
            else:
                earlier += 1
            # Every amend sets the next baseline, including watchdog nudges.
            previous = current
        if later >= chronic_amends:
            first_until = v["until"]
            slip_h = (
                round((until - first_until).total_seconds() / 3600, 1)
                if until and first_until else None
            )
            classes["chronically_extended"].append({
                **base, "amends_total": len(v["amends"]),
                "amends_watchdog": watchdog_amends,
                "moves_later": later, "moves_earlier": earlier, "moves_same": same,
                "slip_hours": slip_h,
                "open_or_terminal": "open" if open_promise else "terminal",
            })
        actions = (
            [a for a in v["amends"] if
             (a.get("meta") or {}).get("writer") != WATCHDOG["amend_writer"]]
            + [a for _, a in v["assess"] if
               a.get("observer") != WATCHDOG["observer"]]
        )
        if open_promise and overdue_h > stale_hours and not any(
            (event_ts := parse_ts(e.get("ts"))) and event_ts > until
            for e in actions
        ):
            classes["unresolvable"].append({
                **base, "until": v["current_until_text"],
                "overdue_hours": round(overdue_h, 1),
            })
        if str(p.get("to") or "").casefold() in ("human:zig", "zig"):
            classes["owed_to_zig"].append({
                **base, "until": v["current_until_text"],
                "overdue_hours": round(overdue_h, 1) if open_promise else None,
            })

    classes["lapsed"].sort(key=lambda r: (
        -(max(0.0, ((parse_ts(r["lapse_ts"]) or now)
                    - (parse_ts(r["until"]) or now)).total_seconds() / 3600)),
        r["id"],
    ))
    classes["chronically_extended"].sort(key=lambda r: (
        -r["moves_later"], -(r["slip_hours"] or 0), r["id"],
    ))
    classes["unresolvable"].sort(key=lambda r: (-r["overdue_hours"], r["id"]))
    classes["owed_to_zig"].sort(key=lambda r: (
        0 if r["outcome_or_state"] in ("owed", "conditional") else
        1 if r["outcome_or_state"] == "lapsed" else 2,
        -(r["overdue_hours"] or 0), r["id"],
    ))
    result = {}
    for name, rows in classes.items():
        result[name] = {
            "count": len(rows),
            "rows": rows,
            "by_seat": dict(sorted(collections.Counter(r["by"] for r in rows).items())),
        }
        if name == "owed_to_zig":
            result[name]["open_count"] = sum(
                r["outcome_or_state"] in ("owed", "conditional") for r in rows
            )
            result[name]["resolved_by_outcome"] = {
                outcome: sum(r["outcome_or_state"] == outcome for r in rows)
                for outcome in OUTCOMES
            }
    result["chronically_extended"]["rule"] = f"moves_later >= {chronic_amends}"
    return result


def audit(rows, now, since, chronic_amends=3, stale_hours=72):
    promises = {}
    by_id = collections.defaultdict(list)
    for r in rows:
        if r.get("type") == "promise" and r.get("id"):
            if r["id"] not in promises:
                promises[r["id"]] = r
        elif r.get("promise"):
            by_id[r["promise"]].append(r)

    dep_state = dependent_states(promises, by_id)

    # window
    if since:
        promises = {
            i: p
            for i, p in promises.items()
            if (parse_ts(p.get("ts")) or now) >= since
        }
    fixture_ids = {
        i
        for i, p in promises.items()
        if str((p.get("meta") or {}).get("dir", "")).startswith("/tmp")
    }
    live = {i: p for i, p in promises.items() if i not in fixture_ids}

    info = {}
    for i, p in live.items():
        meta = p.get("meta") or {}
        evs = by_id.get(i, [])
        amends = [e for e in evs if e.get("type") == "amend"]
        assess = [(n, e) for n, e in enumerate(evs) if e.get("type") == "assess"]
        res_index, res, outcome_event = resolution_of(evs)
        ts = parse_ts(p.get("ts"))
        until = parse_ts(p.get("until"))
        # pinki's fold: the LAST amend in log order wins, unconditionally. An
        # unparseable until there leaves the promise owed but never overdue.
        current_until = until
        current_until_text = p.get("until")
        if amends:
            current_until = parse_ts(amends[-1].get("until"))
            current_until_text = amends[-1].get("until")
        info[i] = {
            "p": p,
            "meta": meta,
            "res": res,
            "res_index": res_index,
            "outcome_event": outcome_event,
            "outcome_index": next(
                (n for n, e in enumerate(evs) if e is outcome_event), None
            ),
            "amends": amends,
            "assess": assess,
            "ts": ts,
            "until": until,
            "current_until": current_until,
            "current_until_text": current_until_text,
            "writer": meta.get("writer") or (
                "pinki-cli" if i.startswith("pnk_") else "unknown"
            ),
            "seat": p.get("by") or "unknown",
            "state": dep_state.get(i),
            "outcome": (outcome_event.get("as") if outcome_event else None)
            or (
                "unknown" if res
                else "expired" if dep_state.get(i) == "expired"
                else "OPEN"
            ),
        }

    total_live = len(live)

    # 2. outcomes per writer / seat
    def outcome_table(key, required=()):
        t = collections.defaultdict(lambda: collections.Counter())
        for v in info.values():
            t[v[key]][v["outcome"]] += 1
            t[v[key]]["total"] += 1
        for name in required:
            t[name]
        return {
            k: {"total": c["total"], **{o: c[o] for o in OUTCOMES}, "OPEN": c["OPEN"],
                "expired": c["expired"]}
            for k, c in sorted(t.items(), key=lambda kv: -kv[1]["total"])
        }

    by_writer = outcome_table("writer", ("pinki-cli", "unknown"))
    by_seat = outcome_table("seat")

    # 3 + 4. cancelled
    cancelled = [v for v in info.values() if v["outcome"] == "cancelled"]
    molt_cancelled = [v for v in cancelled if v["meta"].get("kind") == "molt"]
    done_reason = [
        v
        for v in cancelled
        if DONE_RE.search(str(v["outcome_event"].get("reason") or ""))
    ]

    # 5. violated assessments
    violated_rows = 0
    violated_ids = set()
    violated_then_satisfied = set()
    for i, v in info.items():
        for event_index, a in unsuperseded_assessments(v["assess"]):
            if a.get("state") == "violated":
                violated_rows += 1
                violated_ids.add(i)
                if (v["outcome"] == "satisfied" and v["res_index"] is not None
                        and event_index < v["res_index"]):
                    violated_then_satisfied.add(i)

    # 6. open
    opens = []
    expired = [
        i for i, v in info.items() if v["res"] is None and v["state"] == "expired"
    ]
    for i, v in info.items():
        # pinki: an expired promise is terminal, so it is not open.
        if v["res"] is None and v["state"] != "expired":
            age = (now - v["ts"]).total_seconds() / 3600 if v["ts"] else None
            # pinki rule 4: only an owed promise can be late. A conditional
            # one (antecedent still open or unknown) is never overdue.
            overdue = bool(
                v["state"] == "owed"
                and v["current_until"] and v["current_until"] < now
            )
            opens.append(
                {
                    "id": i,
                    "by": v["seat"],
                    "age_h": round(age, 1) if age is not None else None,
                    "overdue": overdue,
                    "until": v["current_until_text"],
                    "text": (v["p"].get("promise") or "")[:70],
                }
            )
    opens.sort(key=lambda o: -(o["age_h"] or 0))
    overdue = [o for o in opens if o["overdue"]]

    # 7. duplicate open texts per seat
    groups = collections.defaultdict(list)
    for o in opens:
        groups[(o["by"], norm_text(live[o["id"]].get("promise")))].append(
            o["id"]
        )
    dups = [
        {"by": k[0], "text": k[1][:70], "count": len(ids), "ids": ids}
        for k, ids in groups.items()
        if len(ids) > 1
    ]
    dups.sort(key=lambda d: -d["count"])

    # 8. refs, 9. nudges
    with_ref = [
        i for i, v in info.items() if str(v["meta"].get("ref") or "").strip()
    ]
    nudged = [
        i
        for i, v in info.items()
        if any(
            "nudge" in str(a.get("reason") or "").lower() for a in v["amends"]
        )
    ]

    # 10. Horizon median measures the deadline promised at declaration.
    horizon, latency = (
        collections.defaultdict(list),
        collections.defaultdict(list),
    )
    for v in info.values():
        if v["ts"] and v["until"]:
            horizon[v["writer"]].append(
                (v["until"] - v["ts"]).total_seconds() / 60
            )
        if v["res"] is not None and v["ts"]:
            rt = parse_ts(v["res"].get("ts"))
            if rt:
                latency[v["writer"]].append((rt - v["ts"]).total_seconds() / 60)
    medians = {
        w: {
            "horizon_min": med_minutes(horizon.get(w, [])),
            "latency_min": med_minutes(latency.get(w, [])),
        }
        for w in sorted(set(horizon) | set(latency) | {v["writer"] for v in info.values()})
    }

    # 11. id lengths
    id_len = collections.Counter(len(i) for i in info)

    global_audit = global_lists(info, now, chronic_amends, stale_hours)

    cancelled_total = len(cancelled)
    scalars = {
        "promises_total": len(promises),
        "fixture_promises": len(fixture_ids),
        "promises_live": total_live,
        "direct_cli_promises": sum(
            1 for v in info.values() if v["writer"] == "pinki-cli"
        ),
        "cancelled_total": cancelled_total,
        "molt_cancelled": len(molt_cancelled),
        "molt_cancelled_share": share(len(molt_cancelled), cancelled_total),
        "cancelled_reads_done": len(done_reason),
        "violated_assessments": violated_rows,
        "violated_then_satisfied": len(violated_then_satisfied),
        "open": len(opens),
        "expired": len(expired),
        "amended_open": sum(
            1 for v in info.values()
            if v["res"] is None and v["state"] != "expired" and v["amends"]
        ),
        "open_overdue": len(overdue),
        "open_overdue_max_age_h": max(
            (o["age_h"] or 0 for o in overdue), default=0
        ),
        "duplicate_open_groups": len(dups),
        "with_ref": len(with_ref),
        "with_ref_share": share(len(with_ref), total_live),
        "nudged": len(nudged),
        **{f"global_{name}": len(group["rows"]) for name, group in global_audit.items()},
    }
    return {
        "scalars": scalars,
        "by_writer": by_writer,
        "by_seat": by_seat,
        "global": global_audit,
        "medians_by_writer": medians,
        "open_promises": opens,
        "duplicate_open_texts": dups,
        "id_length_distribution": {
            str(k): v for k, v in sorted(id_len.items())
        },
        "violated_promise_ids": sorted(violated_ids),
        "violated_then_satisfied_ids": sorted(violated_then_satisfied),
    }


def triage_table(groups):
    """Count each open or new id once per seat and class."""
    pairs = {}
    for name, group in groups.items():
        new_ids = group.get("new_since_prev")
        new = set(new_ids or [])
        for row in group["rows"]:
            state = row["outcome_or_state"]
            if name == "owed_to_zig" and state == "satisfied":
                continue
            is_open = state in ("owed", "conditional")
            is_new = row["id"] in new
            if not (is_open or is_new):
                continue
            seat = row["by"]
            counts = pairs.setdefault((seat, name), {
                "seat": seat, "class": name, "count": 0, "open": 0,
                "new": None if new_ids is None else 0,
            })
            counts["count"] += 1
            counts["open"] += is_open
            if is_new:
                counts["new"] += 1
    return [pairs[key] for key in sorted(pairs)]


def fmt_delta(cur, prev):
    if prev is None or not isinstance(prev, (int, float)):
        return "n/a"
    d = cur - prev
    if isinstance(cur, float) or isinstance(prev, float):
        d = round(d, 4)
    return f"{d:+g}"


def render(snap, prev):
    s = snap["scalars"]
    ps = (prev or {}).get("scalars", {})
    out = []
    w = out.append
    w(f"pinki audit  ledger={snap['ledger']}  generated={snap['generated_at']}")
    w(
        f"window: since={snap['window']['since'] or 'all rows'}  now={snap['window']['now']}"
        f"  cut={snap['window']['cut'] or 'none'}  (bad ledger lines: {snap['bad_lines']})"
    )
    w("")
    w(f"{'metric':<28}{'value':>10}" + (f"{'delta':>10}" if prev else ""))
    for k, v in s.items():
        line = f"{k:<28}{v:>10}"
        if prev:
            prior = ps.get(k)
            if k == "global_chronically_extended":
                prior = snap["global"]["chronically_extended"].get("prev_count")
            line += f"{fmt_delta(v, prior):>10}"
        w(line)

    def table(title, tbl):
        w("")
        w(title)
        columns = (("total", 6), ("satisfied", 10), ("cancelled", 10),
                   ("released", 9), ("lapsed", 8), ("refused", 8), ("OPEN", 6),
                   ("expired", 9))
        w(f"  {'name':<20}" + "".join(f"{key:>{width}}" for key, width in columns))
        for k, c in tbl.items():
            w(f"  {k[:20]:<20}" + "".join(
                f"{c[key]:>{width}}" for key, width in columns
            ))

    table("by writer (meta.writer)", snap["by_writer"])
    table("by seat (by)", snap["by_seat"])
    w("")
    w("triage by seat and class")
    w(f"  {'seat':<20} {'class':<22} {'count':>6} {'open':>6} {'new':>6}")
    for row in snap["triage"]:
        new = row["new"] if row["new"] is not None else "n/a"
        w(f"  {row['seat']:<20} {row['class']:<22} "
          f"{row['count']:>6} {row['open']:>6} {new:>6}")
    for name, group in snap["global"].items():
        rows = group["rows"]
        w("")
        if prev:
            prior = group.get("prev_count")
            new_ids = group.get("new_since_prev")
            new_text = ",".join(new_ids[:10]) if new_ids else (
                "none" if new_ids == [] else "n/a"
            )
            if new_ids and len(new_ids) > 10:
                new_text += f" and {len(new_ids) - 10} more"
            w(f"global {name}  now={len(rows)}  "
              f"prev={prior if prior is not None else 'n/a'}  new={new_text}")
        else:
            w(f"global {name} ({len(rows)})")
        w(f"  {'id':<25} {'by':<18} {'to':<18} {'state':<12} detail")
        for row in rows[:10]:
            detail = " ".join(
                f"{key}={value}" for key, value in row.items()
                if key not in ("id", "by", "to", "outcome_or_state")
            )
            w(f"  {row['id']:<25} {row['by']:<18} {str(row['to']):<18} "
              f"{row['outcome_or_state']:<12} {detail}")
        if not rows:
            w("  (none)")
        if len(rows) > 10:
            w(f"  and {len(rows) - 10} more")
    w("")
    w(
        "median minutes by writer (horizon = until-ts, latency = declare-to-resolve)"
    )
    for k, m in snap["medians_by_writer"].items():
        w(
            f"  {k[:20]:<20}horizon={m['horizon_min']}  latency={m['latency_min']}"
        )
    w("")
    w(
        "id length distribution: "
        + ", ".join(
            f"{k}:{v}" for k, v in snap["id_length_distribution"].items()
        )
    )

    def open_list(title, items):
        w("")
        w(title)
        for o in items:
            age = f"{o['age_h']}h" if o["age_h"] is not None else "n/a"
            w(f"  {age:>8}  {o['id']}  {o['by']:<10}")
        if not items:
            w("  (none)")

    open_list(
        "open + overdue", [o for o in snap["open_promises"] if o["overdue"]]
    )
    open_list(
        "open, not yet due",
        [o for o in snap["open_promises"] if not o["overdue"]],
    )
    w("")
    w("duplicate open texts per seat")
    for d in snap["duplicate_open_texts"]:
        w(f"  x{d['count']} {d['by']}: {', '.join(d['ids'])}")
    if not snap["duplicate_open_texts"]:
        w("  (none)")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Read-only audit of the pinki ledger."
    )
    ap.add_argument("--ledger", default=DEFAULT_LEDGER)
    ap.add_argument(
        "--since", help="ISO time; only promises declared at or after it"
    )
    ap.add_argument("--cut", help="ignore rows with ts after this ISO time; "
                    "keep undated rows and use the cut as the default clock")
    ap.add_argument("--now", help="ISO time; override the clock (tests)")
    ap.add_argument("--chronic-amends", type=int, default=3,
                    help="minimum non-watchdog moves to a later deadline "
                         "for the chronic list (default: 3)")
    ap.add_argument("--stale-hours", type=float, default=72,
                    help="minimum overdue hours for unresolvable list (default: 72)")
    ap.add_argument("--json", metavar="PATH", help="write the snapshot here")
    ap.add_argument(
        "--prev", metavar="PATH", help="earlier snapshot, for a delta column"
    )
    a = ap.parse_args(argv)

    if a.chronic_amends < 1 or a.stale_hours < 0:
        ap.error("--chronic-amends must be >= 1 and --stale-hours must be >= 0")

    if not os.path.isfile(a.ledger):
        print(f"pinki-audit: ledger not found: {a.ledger}", file=sys.stderr)
        return 2
    cut = parse_ts(a.cut)
    now = parse_ts(a.now) if a.now else (cut or datetime.now(UTC))
    since = parse_ts(a.since) if a.since else None
    if now is None or (a.since and since is None) or (a.cut is not None and cut is None):
        print("pinki-audit: --now/--since/--cut must be ISO-8601", file=sys.stderr)
        return 2
    try:
        rows, bad = load_rows(a.ledger, cut)
    except OSError as e:
        print(
            f"pinki-audit: cannot read ledger {a.ledger}: {e}", file=sys.stderr
        )
        return 2

    prev = None
    if a.prev:
        try:
            with open(a.prev, encoding="utf-8") as fh:
                prev = json.load(fh)
        except (OSError, json.JSONDecodeError) as e:
            print(
                f"pinki-audit: cannot load --prev {a.prev}: {e}",
                file=sys.stderr,
            )
            return 2

    snap = {
        "generated_at": iso(now),
        "ledger": a.ledger,
        "window": {"since": iso(since) if since else None,
                   "cut": iso(cut) if cut else None, "now": iso(now)},
        "bad_lines": bad,
    }
    snap.update(audit(rows, now, since, a.chronic_amends, a.stale_hours))
    if prev is not None:
        previous_global = prev.get("global", {})
        for name, group in snap["global"].items():
            previous = previous_global.get(name, {})
            previous_rows = previous.get("rows")
            if isinstance(previous_rows, list):
                previous_ids = {old.get("id") for old in previous_rows}
                same_rule = group.get("rule") == previous.get("rule")
                group["prev_count"] = len(previous_rows) if same_rule else None
                group["new_since_prev"] = [
                    r["id"] for r in group["rows"] if r["id"] not in previous_ids
                ]
            else:
                group["prev_count"] = group["new_since_prev"] = None
    snap["triage"] = triage_table(snap["global"])
    print(render(snap, prev))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(snap, fh, indent=2, sort_keys=False)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
