---
name: aaif-radar
description: Scan AAIF submissions and scores for trends, opportunities and grading changes. Write a private report and a participant-free note. Run as Part 1 of /aaif-weekly or on demand. Never post to AAIF.
---

# /aaif-radar — the AAIF submissions-landscape radar

`/aaif-review` looks *inward* (score our contribution before we submit). **`/aaif-radar`
looks *outward*:** it watches the whole `aaif/ambassadors` submissions repo so we can see
trends, spot topic bloat / over-rotation, surface under-served lanes (opportunity +
inspiration), and stay in sync with how the automated reviewer grades. Read-only.

## ⛔ The one rule that governs this skill (do not violate)

The scan reads **other ambassadors' submissions and scorecards**. Per the repo's hard rule
(CLAUDE.md): **never write about, name, rank, or hypothesize about other participants in
anything committed or published.** So this skill has **two outputs with a hard wall between
them**:

| Output | Location | Committed? | May name peers? |
|---|---|---|---|
| **Full report** | `.local/radar/YYYY-Www.md` | ❌ gitignored | ✅ yes — landscape awareness lives here |
| **Distilled note** | a **closed `note` bead** (`br`) | ❌ private store | ❌ **NEVER** — participant-free model only |

The note bead preserves *what we learned* (type/project trend deltas, scoring calibration,
opportunity lanes framed around **developer value**) with **zero** named peers, zero ranking,
zero "better than X". If a learning can't be stated without naming a peer, it stays in
`.local/` only. When in doubt, it goes in `.local/`, not the bead.

## Modes

- **Interactive.** Show highlights. Route decisions through the desk.
- **Autonomous.** Follow `/aaif-weekly` Part 1 for reporting, commits and
  notification (aaif-ub9x, 2026-10-15). Continue without waiting for a reply.

Detect autonomous mode the usual way (a `/pulse`-style injected tick / no interactive
follow-up expected); default to the autonomous contract if unsure.

## The scan

Prereq: `gh` authed as `azigler` with read access to the private `aaif/ambassadors` repo.

### 1. Snapshot the submissions (issues)
```bash
gh api --paginate 'repos/aaif/ambassadors/issues?state=all&per_page=100' \
  --jq '.[] | select(.pull_request==null) | select(.title|startswith("[Submission]")) |
        {n:.number, state:.state,
         status:([.labels[].name]|map(select(startswith("status:")))|join(",")),
         title:.title, created:.created_at}'
```
Statuses in play: `needs-agent-review` (submitted, unscored) · `needs-info` ·
`scorecard-pr-opened` (scored, PR open) · `approved` · `rejected`.

### 2. Snapshot the scorecards (the source of truth for points)

Set SOURCE to the owner/repo in the prerequisite. Read the local files
once. Keep the output in the scratch directory and discard it on error.

```bash
D=$(mktemp -d) || exit 1
gh repo clone "${SOURCE:?set SOURCE to the repo above}" "$D" -- --depth 1 || exit 1
python3 - "$D/scorecards" >"$D/cards.jsonl" <<'PYTHON'
import datetime, json, sys
from pathlib import Path

first = datetime.date.today().replace(day=1)
months = {day.strftime('%Y/%m') for day in (first, first - datetime.timedelta(days=1))}
cards = sorted(Path(sys.argv[1]).glob('*/*/*.json'))
if not cards:
    sys.exit('No scorecards found. Check access and layout.')
for path in cards:
    month = path.parent.relative_to(sys.argv[1]).as_posix()
    card = json.loads(path.read_text())
    own = card['ambassador']['github'].lower() == 'azigler'
    print(json.dumps(dict(recent=month in months, own=own, card=card)))
PYTHON
echo "$D/cards.jsonl"   # the next steps read this path; D is gone after this call
```
The clone is private. Remove the printed folder, by its literal path, when the report is written.
Schema (v1.0) fields that matter: `contribution.detected_type`, `contribution.projects[]`,
`scoring.base_points`, `scoring.total_points`, `review.confidence`,
`review.human_review_required`, `dates.recognition_month`, `promotion.promotable`.
Use the full set for calibration, `recent` for this month and last, and
all `own` cards for Step 2.5, including older months.

### 2.5. Our OWN issues + scorecards (the W38 blind spot)
```bash
gh api --paginate 'repos/aaif/ambassadors/issues?state=all&creator=azigler&per_page=100' \
  --jq '.[] | select(.pull_request==null) | "\(.number) \(.state) \([.labels[].name]|map(select(startswith("status:")))|join(",")) \(.title)"'
```
Diff every azigler card against `SUBMISSIONS.md` and the open `submission:` beads. The scorecard
*count* delta cannot see a card that landed before the previous baseline — W38 found our #703
(`podcast_guest` 20, approved 2026-08-22) still carried as "pending" four weeks later. A mismatch
is fixed **in this run** (row + totals + bead close with the scorecard as evidence), then reported
to the desk as a record. `state.json` keeps `own_scorecards` for the next diff.

**Monthly-floor guard (aaif-ambassador-program-18o.37).** The floor is ≥1 submitted contribution per
calendar month, and late entries are not recalculated, so the weekly run is also the floor's
timer. From the same own-issues list, count azigler `[Submission]` issues whose `created_at` falls
in the current month (PT):
```bash
M=$(date +%Y-%m)   # PT, the program's month for our purposes; created_at is UTC, so localtime turns it into PT
gh api --paginate "repos/aaif/ambassadors/issues?state=all&creator=azigler&per_page=100" \
  --jq "[.[] | select(.pull_request==null) | select(.title|startswith(\"[Submission]\")) | select(.created_at|fromdate|localtime|strftime(\"%Y-%m\")==\"$M\")] | length"
```
- **≥1** → floor met; the report says so, with the issue number.
- **0 and day-of-month < 8** → report the anchor in flight (the in-progress `submission:`/spec bead,
  live-state tagged). No bead.
- **0 and day-of-month ≥ 8, month RULED** → first check `br list --label floor-ruled-$M --all`.
  A hit means Zig has already ruled on this month's anchor (e.g. aaif-mik5, 2026-10: "I don't think
  we want to force anything here"). Do not file the menu bead. The report states the open floor
  plainly, cites the ruling bead, and lists any candidate that has EMERGED since: lab or studio work
  that ties back to an AAIF project. A candidate goes to the desk as news, never as a pick-now ask.
  Asking again for a decision he has already made is exactly the forced pick he declined.
- **0 and day-of-month ≥ 8, not ruled** → **notable**: file the P1 `human:` bead (MENU shape below:
  the two or three most-ready `submission:` beads with predicted type/points, plus *none-for-now*)
  and route it through the desk. Continue the pass. If he answers "none" or "don't force it",
  record his ruling on that menu task and label it `floor-ruled-<YYYY-MM>`.
Record `floor: {month, count, issue}` in `state.json`.

### 3. Delta vs last run (the ledger makes it a *radar*, not a snapshot)
State lives at `.local/radar/state.json` — last-seen max issue number, scorecard count, and
the prior type/project distribution. Compute **what changed this week**: new submissions, new
scorecards, new rejections, and any movement in the distributions. First run = baseline (say so).

## The analysis (what the report answers)

1. **Volume + status flow** — new submissions this week; how many scored / approved / rejected.
2. **Type distribution + trend** — count by `detected_type`; the week-over-week delta. Which
   types are crowding in.
3. **Project distribution + trend** — count by AAIF project; where the attention is massing.
4. **Over-rotation / bloat** — topics or (type × project) cells that are getting saturated
   (e.g. "N more 'what is MCP' blog_posts this week"). Saturation = lower marginal value there.
5. **Under-served lanes = our opportunities** — types/projects/topics with little or no
   coverage that fit Zig's lane (agentgateway o11y/governance, MCP 7-28 stateless, goose local
   inference, deep empirical/academic, conference talks). Frame as **opportunity + developer
   value**, never as out-competing anyone.
6. **Grading calibration** — do observed `detected_type → base_points` still match our map in
   `.local/research/aaif-review-system.md`? Any **new type** seen? Any **new rejection reason**?
   Any **adjustment** (total ≠ base)? Drift → flag to update the model + `/aaif-review`.

## Outputs (produce both, every run)

### Output 1 — full report → `.local/radar/YYYY-Www.md`
Private, gitignored. Peer-specific detail allowed. Structure: header (week, date range,
counts) → the 6 analyses above → an "inspiration / opportunities for us" section (specific,
may reference specific submissions since it's private) → calibration notes → update
`.local/radar/state.json`.

**Live-state tag rule (aaif-1bw):** every bead id the report (or the Notify section's
human bead, below) names carries that id's store status, resolved **at generation time**, as a bracketed
tag right after the id — `aaif-51g [CLOSED]`, `aaif-i5a [OPEN]`, `aaif-omn [IN_PROGRESS]`,
`aaif-xyz [TOMBSTONE]`. This is the DERIVE rung, not editorial care: the motivating instance
is aaif-51g, which shipped 2026-08-28, then got rendered as an unclaimed "ship or concede"
ask in aaif-1oh the very next day and again in the W36 radar — because the generator never
checked the store.

### Output 1.5 — live-state lint gate (must exit 0 before the note bead + the human bead)
```bash
python3 bin/radar-live-state-lint.py .local/radar/<YYYY-Www>.md
```
Fix every reported line (tag it, correct a wrong tag, or resolve an unknown id) and re-run
until it exits 0. **Neither the note bead (Output 2) nor the Notify section's human bead is
written until this passes** — a report that fails this gate has an unresolved live-state
claim in it.

### Output 2 — closed `note` bead (participant-FREE)
```bash
br create -t note -p 3 "radar: <YYYY-Www> AAIF landscape learnings" \
  -d "<participant-free distillation: type/project trend deltas; over-rotation signal;
      under-served lanes as opportunity+dev-value; grading calibration (model still holds? / drift);
      NO named peers, NO ranking.>"
br close <id>   # no git commit: the bead store is on the bd server (aaif-lgyr)
```
Close the note as the last bead step. If more work follows, touch an open bead first
(`bash ~/.agents/agents/lib/bead-claim.sh touch "$CLAUDE_CODE_SESSION_ID" <open-id> radar`):
the cost report credits no row to a closed bead (harnessd-6xqv1).
This is the durable memory of what each week taught us. The store is private, and the note still carries
only the model, never the people.

### Output 3 — a `pulse-ledger` row (radar is a pulse loop; every run leaves a ledger)
**Inside `/aaif-weekly` (the timer path), SKIP this output:** that pass writes ONE
`aaif-weekly` row per fire and carries the radar result in its note. The block below is
for a manual run only.

For a change, run both proof checks from the aaif root before recording
`done` (explore-len0). The commit hook only checks handoffs. For no change
use `quiet` without proof. Set NOTE to a participant-free summary.

```bash
W=$(date +%G-W%V)
report=.local/radar/$W.md
proof="grep -q '^# AAIF submissions radar' $report && grep -q '## State updated' $report"
case ${OUTCOME:?set done or quiet} in
  done) bash -c "$proof" || exit 1 ;;
  quiet) ;;
  *) exit 2 ;;
esac
jq -nc --arg ts "$(date -u +%FT%TZ)" --arg note "${NOTE:?}" \
  --arg o "$OUTCOME" --arg p "$proof" \
  '{ts:$ts,row:"aaif-radar",outcome:$o,note:$note}
   + (if $o=="done" then {proof:{kind:"cmd",cmd:$p}} else {} end)' >> refs/pulse-ledger.jsonl
```

Commit the ledger by explicit path on a manual run.

## Notify (only when it matters)

**Shape of the `human:` bead when you do file one (W37 lesson, 2026-09-12):** offer a MENU,
not a situation — two or three concrete options with their predicted type/points, the
project's own stated asks where they exist, the coverage gap measured rather than asserted,
and an explicit *none-for-now* on the menu. Zig ruled on the Agent Router bead in one pass
with no follow-up question because it was shaped that way; a bead that only reports a
situation gets a conversation instead of a ruling. And every bead id the bead names carries
its store-status tag (the live-state lint rule above).

Only a decision needs a P1 `human:` menu and a desk request. Report
opportunities, saturation, scoring drift and rejection patterns as news
under `/aaif-weekly` Part 1. Never send a separate push.

## Calibration loop (keep /aaif-review honest)
When grading drifts from `.local/research/aaif-review-system.md` (new type, changed base,
new adjustment/rejection rule), update that file (and note it) so `/aaif-review`'s type→points
predictions stay accurate. This is the whole point of "stay in sync with Angie's grading."

**The fold-back rule (non-negotiable):** any grading-model refinement the radar discovers —
a changed base, a new type, a new/adjusted ladder rung, a new adjustment or rejection rule —
MUST **also** land as a diff to the public `/aaif-review` skill
(`.claude/skills/aaif-review/SKILL.md`) or a filed bead against it, in the **same** run that
updates the private notes. It can **never** live only in a private note. `/aaif-review` is the
operational gate every point prediction runs through; if the model shifts in `.local/` but the
skill isn't updated, every prediction silently goes stale (exactly the 5/15/25 → 5/10/15/25
`project_contribution` drift the W28 scan caught). Private note and public skill move together,
or the refinement isn't done.

## Guardrails
- **Read-only.** Never open an issue/PR/comment on any AAIF surface. No writes to `aaif/*`.
- **The two-output wall** (above) is the load-bearing rule — peers in `.local/` only.
- **Opportunity framing, never rivalry** — even in `.local/`, keep the tone generous;
  the point is where *developer value* is missing, not out-scoring anyone.
- Autonomous runs never block on AskUserQuestion (file a `human:` bead instead).
