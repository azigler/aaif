---
name: aaif-radar
description: Weekly read-only scan of the AAIF ambassadors submissions repo — what's being submitted + scored, where the topic bloat / over-rotation is, which lanes are under-served (our opportunities), and whether the automated reviewer's grading still matches our documented model. Emits a PRIVATE full report to .local/radar/ and a participant-FREE closed `note` bead to preserve learnings, and notifies only when something is notable. Read-only; never posts to any AAIF surface. Pairs with /aaif-review (which scores OUR piece). Runs weekly as Part 1 of /aaif-weekly (the pulse-aaif-weekly timer, Sat 15:00 PT), or on demand ("scan the landscape", "what's the submission trend", "is Angie's scoring still in sync").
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

- **Interactive** (Zig types `/aaif-radar`): may surface highlights via AskUserQuestion.
- **Autonomous** (timer-fired as Part 1 of `/aaif-weekly`, unit `pulse-aaif-weekly`, which
  replaced the retired radar timer on 2026-10-15, aaif-ub9x): **never blocks.** Writes the report +
  the note bead, files a P1 `human:` bead + push **only if notable**, then ends. (Inside
  `/aaif-weekly` there is no push: that pass's one desk mail carries it, and it makes the commit.) (Global rule:
  scheduled runs never escalate to AskUserQuestion.)

Detect autonomous mode the usual way (a `/pulse`-style injected tick / no interactive
follow-up expected); default to the autonomous contract if unsure.

## The scan (all queries verified against the live private repo)

Prereq: `gh` authed as `azigler` with read access to the private `aaif/ambassadors` repo.

### 1. Snapshot the submissions (issues)
```bash
# Faster for the scorecards: one `git clone --depth 1` into a scratch dir (about 1 s), then read
# the JSON files on disk. Do not fetch them one by one through the API.
gh api --paginate 'repos/aaif/ambassadors/issues?state=all&per_page=100' \
  --jq '.[] | select(.pull_request==null) | select(.title|startswith("[Submission]")) |
        {n:.number, state:.state,
         status:([.labels[].name]|map(select(startswith("status:")))|join(",")),
         title:.title, created:.created_at}'
```
Statuses in play: `needs-agent-review` (submitted, unscored) · `needs-info` ·
`scorecard-pr-opened` (scored, PR open) · `approved` · `rejected`.

### 2. Snapshot the scorecards (the source of truth for points)
```bash
# list this month + last month's scorecards
for M in 2026/06 2026/07; do
  gh api "repos/aaif/ambassadors/contents/scorecards/$M" --jq '.[].path' 2>/dev/null
done
# fetch one scorecard JSON (base64-decode the contents API)
gh api "repos/aaif/ambassadors/contents/<path>" --jq '.content' | base64 -d
```
Schema (v1.0) fields that matter: `contribution.detected_type`, `contribution.projects[]`,
`scoring.base_points`, `scoring.total_points`, `review.confidence`,
`review.human_review_required`, `dates.recognition_month`, `promotion.promotable`.
(For a batch tabulation, loop the paths and `base64 -d | jq` each — a small fleet of
`gh api` calls; if the shell environment fights you, fetch paths first then decode.)

### 2.5. Our OWN issues + scorecards (the W38 blind spot)
```bash
gh api --paginate 'repos/aaif/ambassadors/issues?state=all&creator=azigler&per_page=100' \
  --jq '.[] | select(.pull_request==null) | "\(.number) \(.state) \([.labels[].name]|map(select(startswith("status:")))|join(",")) \(.title)"'
grep -i azigler <scorecard-path-list>   # then decode each and read type / base / recognition_month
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
M=$(date +%Y-%m)   # PT, the program's month for our purposes
gh api --paginate "repos/aaif/ambassadors/issues?state=all&creator=azigler&per_page=100" \
  --jq "[.[] | select(.pull_request==null) | select(.title|startswith(\"[Submission]\")) | select(.created_at|startswith(\"$M\"))] | length"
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
  and push. A month is lost once it closes, so an UNRULED empty floor is always a decision. When
  he answers "none" or "don't force it", record the ruling as a `-t decision` bead labelled
  `floor-ruled-<YYYY-MM>` so the next run takes the branch above.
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
for a by-hand radar run only. A pulse loop MUST leave a
ledger row the harness dashboard can read (no ledger-less ticks). Append ONE line to
`/home/ubuntu/aaif/refs/pulse-ledger.jsonl` with `"row":"aaif-radar"`. **Participant-free**
(this file is committed + read cross-machine — same rule as the bead: model only, never people):
```bash
TS=$(date -u +%FT%TZ)
printf '%s\n' "{\"ts\":\"$TS\",\"row\":\"aaif-radar\",\"outcome\":\"done\",\"proof\":{\"kind\":\"cmd\",\"cmd\":\"grep -q '^# AAIF submissions radar' .local/radar/<YYYY-Www>.md && grep -q '## State updated' .local/radar/<YYYY-Www>.md\"},\"note\":\"radar <YYYY-Www> — <N new subs, trend deltas; participant-free>\"}" \
  >> /home/ubuntu/aaif/refs/pulse-ledger.jsonl
git -C /home/ubuntu/aaif add refs/pulse-ledger.jsonl && git -C /home/ubuntu/aaif commit -m ":card_file_box: pulse: aaif-radar <YYYY-Www> ledger row"
```
Substitute every `<YYYY-Www>` with this run's week (e.g. `2026-W28`). The `kind:cmd`
proof RE-RUNS at commit — it greps the radar report for two structural markers a stub
lacks (bare `kind:artifact` file-exists is rejected fleet-wide as a stub-passable
no-op; `explore-len0`). `.local/` is gitignored but the file is on disk, so the grep
resolves from the aaif root. A run with nothing new still logs `"outcome":"quiet"` (no
proof needed). First run creates the file.

## Notify (only when it matters)

**Shape of the `human:` bead when you do file one (W37 lesson, 2026-09-12):** offer a MENU,
not a situation — two or three concrete options with their predicted type/points, the
project's own stated asks where they exist, the coverage gap measured rather than asserted,
and an explicit *none-for-now* on the menu. Zig ruled on the Agent Router bead in one pass
with no follow-up question because it was shaped that way; a bead that only reports a
situation gets a conversation instead of a ruling. And every bead id the bead names carries
its store-status tag (the live-state lint rule above).

File a **P1 `human:` bead + push notification** (inside `/aaif-weekly`: the bead + its one
desk mail, no push) if the week shows: a clear **new opportunity**
in Zig's lane, meaningful **over-rotation** worth steering around, a **grading-model drift**
(so `/aaif-review` predictions stay honest), or a **rejection pattern** worth avoiding.
A quiet week = write the report + note bead, no notification.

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
