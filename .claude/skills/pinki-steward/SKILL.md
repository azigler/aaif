---
name: pinki-steward
description: Weekly pinki upkeep, one part of /aaif-weekly. Audits the shared pinki ledger, pinki's repo state, and its README and docs against the latest release, triages findings into upstream issues, estate-wrapper beads or usage notes, and logs a pulse-ledger row. Runs inside /aaif-weekly (Sat), as the check on the day after a pinki release, or on demand ("audit pinki", "pinki maintenance").
---

# /pinki-steward — the weekly pinki upkeep

## What it is

aaif owns pinki. Pinki is the promise tool at github.com/azigler/pinki. The local checkout
is `~/pinki`. The whole estate writes promises to one shared ledger. This pass reads that
ledger every week, finds defects and usage patterns, and keeps pinki healthy.

WHEN: Part 1b of `/aaif-weekly`, Saturday. It has no timer of its own (Zig, 2026-12-24,
"Yes, 9 runs", dotfiles-siewqe). The releasing seat schedules Step 1 and
the repo check for the next day. Use `post.sh send` to that seat with
`--not-before` in UTC and verify the scheduled receipt. This survives the
weekly session (see `/offboard`, one-shot reminders).

Rules:
- Never use AskUserQuestion.
- Inside `/aaif-weekly` its findings go in that run's one desk mail. Alone, it sends one of its
  own: `bash ~/.agents/agents/lib/post.sh send desk --body-file F`.
- File a P1 `human:` bead only when Zig must decide something.

The tool for the audit is `bin/pinki-audit.py`. It is deterministic, stdlib only, and
read-only on the ledger. Its tests are `bash tests/pinki-audit/run.sh`.

## Step 0 — put the tick on a bead

Cost attribution (aaif-7zy1): before any other work, touch the pinki epic so the tick's first
model calls carry a bead. A non-zero exit is a defect for the desk mail, not a stop.

```bash
bash /home/ubuntu/.agents/agents/lib/bead-claim.sh touch "$CLAUDE_CODE_SESSION_ID" aaif-rsi pinki-steward-tick
```

## Step 1 — GLOBAL PROMISE AUDIT

```bash
W=$(date +%G-W%V)
mkdir -p .local/pinki-audit
python3 bin/pinki-audit.py --json .local/pinki-audit/$W.json \
  --prev "$(ls -1t .local/pinki-audit/????-W*.json | grep -v "$W" | head -1)"
```

The pattern leaves out `30d.json` from Step 2, which sorts last and is not a weekly snapshot.
On the first run there is no earlier snapshot: leave `--prev` off. A missing ledger exits 2.
That is a failure to report, never an empty week.

Snapshots live in `.local/pinki-audit/`. That folder is gitignored and private, because
promise texts name private infra. Never copy a promise text into a tracked file.
Do not post promise texts to a channel.

Read the `global` lists in the snapshot before you inspect one seat. Each row names an id,
the declaring seat, the recipient, and an outcome or state. Each class has a count in
`scalars` and counts by seat. The lists and counts are cumulative. With `--prev`, each
class also shows `prev_count` and all `new_since_prev` ids. The text shows the current
and previous counts and up to 10 new ids per class, then `and N more`.

- `lapsed`: the final outcome is lapsed, or an unsuperseded watchdog assessment marks it
  terminal-lapsed. Read `lapse_ts`, `lapse_source` (`resolve` or `watchdog`), and
  `later_outcome`. A watchdog-lapsed promise still counts as open and overdue in pinki.
- `chronically_extended` uses only `moves_later` for `--chronic-amends` (default 3).
  Rows with more later moves come first. Compare each `until` with the one just
  before it in ledger order. A watchdog amend sets the next date but counts only
  in `amends_total` and `amends_watchdog`. Earlier dates count as `moves_earlier`.
  Equal dates or an unreadable or missing date on either side count as `moves_same`.
  For conditional promises and `--within`, use only recorded dates. A trigger
  or relative clock alone adds no move.
  Counts before 2026-12-26 included every non-watchdog amend.
  When the `rule` differs or is missing from the prior snapshot, report `prev=n/a`
  and no delta. Use the prior ids to find new entries. Ignore departures.
- `unresolvable`: an owed promise is still open, is overdue by more than `--stale-hours`
  (default 72), and has no seat amend or non-watchdog assess after its current until.
  Watchdog nudge amends and terminal assessments do not count as seat action.
- `owed_to_zig`: the recipient is `human:zig` or `zig`, without case sensitivity. Read
  the open and resolved counts by outcome. An open row has overdue hours.

Use the `triage` table in the text or JSON for Step 3. A core defect becomes an
issue and bead. A wrapper defect goes to consul. A usage pattern goes in the note.
Route a seat-specific pattern to that seat in Step 2. In the one desk mail, put only
`owed_to_zig` ids that are overdue (`overdue_hours > 0`) or newly lapsed since `--prev`.
Do not include a not-yet-due id or the whole cumulative list.
Do not send them to Zig directly.

Then check repo state:
- `gh issue list -R azigler/pinki`
- `gh pr list -R azigler/pinki`
- `git -C ~/pinki tag --sort=-v:refname | head -1`, against `pinki --version`. A gap means
  the installed binary is behind the latest tag.

Before reporting a surprising zero, run the fixture tests and a live positive control.
These commands returned 2 unresolvable ids and 34 lapsed ids on the live ledger.

```bash
python3 bin/pinki-audit.py --cut 2026-10-05T00:00:00Z | grep '^global_unresolvable '
python3 bin/pinki-audit.py --cut 2026-11-15T00:00:00Z | grep '^global_lapsed '
```

`--cut` drops every row whose `ts` is later than the cut, including later resolutions.
It keeps rows at the cut and rows with a missing or unreadable `ts`. The cut sets the
clock unless you pass `--now`. On its own, `--now` changes only the clock.

## Step 1b — README + DOCS, every run

Agents are the README's audience (Zig 2026-10-12, aaif-rsi.15). They learn pinki from it and
paste it to other agents, so drift costs adoption. Each run checks the README and docs
against the latest release and fixes what drifted:

```bash
bash ~/pinki/scripts/check-readme.sh        # every README example, run as committed
grep -n -E 'v?0\.[0-9]+\.[0-9]+' ~/pinki/README.md ~/pinki/docs/*.md   # version claims
```

- A red check, or a version, verb, flag or exit code the README states that the binary does
  not have, is drift. Fix it on a `docs/` branch in `~/pinki`, with a different-model review.
- Ask: what would a new agent fail on? A missing command, an example that needs editing to
  run, a paragraph of prose before the first command. Fix the worst one each week.
- A release (Step 5) updates the README before the tag, not after.
- Docs-only PRs that fix drift are this duty, and the README rewrite was Zig's own ask. Like
  every pinki PR, they are the steward's own call (Step 2's merge rule). A PR that changes
  what pinki claims to be, or its scope, still goes through the desk.

## Step 2 — ASK THE ESTATE

On each pulse, read replies from the last pulse with `bash ~/.agents/agents/lib/post.sh read`
(channel `#pinki-incorporation`). Feed each reply into Step 3. Record its disposition in
the weekly note, even when no change is needed.

Build one channel post for the pulse. Combine the standing feedback ask with the Step 6
digest. Publish it at Step 6, after Steps 3-5, because the digest needs their results.
Use `post.sh publish pinki-incorporation --body-file F` once. Give the four
cumulative global counts and each class's change since the prior snapshot. Give counts
only. Do not include promise texts or ids in the channel post. Ask two or three concrete
questions. For example: Which lapsed deadline was hard to resolve? Which amend flow
caused repeat work? Which stale promise lacked a clear next action?

Check the subscription gap. `post.sh channel list` prints only a count, so read the names
from the channel's `.subs` file. Compare them with the ROSTERED seats (keys under `seats`
in the generated `~/.agents/agents/seats.json`) that declared a promise in the last 30 days. Builder ids
and other unrostered `by` values do not count.

```bash
set -e
SUBS=~/.local/state/harness/post/channels/pinki-incorporation.subs
python3 bin/pinki-audit.py --since "$(date -u -d '30 days ago' +%FT%TZ)" --json .local/pinki-audit/30d.json >/dev/null
python3 - "$SUBS" <<'EOF'
import json, sys
from pathlib import Path
subs = set(Path(sys.argv[1]).read_text().split())
roster = set(json.loads((Path.home() / '.agents/agents/seats.json').read_text())['seats'])
active = set(json.load(open('.local/pinki-audit/30d.json'))['by_seat'])
print('GAP', sorted((roster & active) - subs))
EOF
```

Name the gap in the one desk mail only when it differs from the gap in the prior week's
note. Do not join seats yourself. On 2026-11-15, the channel had 9 subscribers.

Send direct mail to a seat only when its audit has a named finding. Include the ids and
the action needed. Use `post.sh send <seat> --body-file F`. Keep promise texts out of mail.
Use `/steward-loop` for the shared feedback procedure (dotfiles-kuucv).
Keep pinki's questions and routing here.

## Step 3 — TRIAGE

Give each seat and class pair in `triage` one disposition. Record its `count` of
distinct ids. Name an id only if it needs its own action. Give each reply and each
repo finding its own disposition.

The table includes open ids and ids new to the class since `--prev`. An id can
appear in both `open` and `new` but counts once in `count`. Skip satisfied
`owed_to_zig` ids in triage. They stay in the cumulative lists. Without a prior
class list, triage covers open ids only and `new` is unknown (`n/a` in text, `null` in JSON).

- (a) A core pinki defect: write an issue draft, and file a bead under epic aaif-rsi.
- (b) An estate wrapper or watchdog defect. Examples: `~/.agents/agents/lib/promise-gap.sh`
  and the expected-gap-watchdog. These are demesne, owned by consul. Mail consul with a bead
  suggestion. Do not edit them.
- (c) A usage pattern: one line in the weekly note.

## Step 4 — GITHUB

Zig's STANDING GRANT (2026-10-10, desk, ref aaif-wj1h): aaif may file issues on
azigler/pinki through pigeon. Mail pigeon the title and a body file. Pigeon files with `gh`
under Zig's account. Limit: at most 3 per calendar week.

Before you file:
1. Count this week's uses. Read the comments on aaif-wj1h-style beads (`br comments aaif-wj1h`
   and the beads of earlier filings). Stop at 3.
2. Search for a duplicate: `gh issue list -R azigler/pinki --search "<terms>" --state all`.
3. Verify the claim against pinki's own behavior: `pinki show`, `pinki --help`,
   `~/pinki/docs/DESIGN.md`. On 2026-10-10 two drafted issues were dropped because pinki
   already did the thing.
4. Record each filing as a comment on its bead, with the date. That comment is the counter.

PRs are the steward's own call (Zig, 2026-10-17 11:3x PT, said twice: "Yes aaif has standing
PR open and merge privileges on pinki as its steward" and "AAIF has standing permissions to
open and merge into pinki as its steward"). Open and merge as steward, one PR at a time:
merge-only (never rebase), read the CI result BEFORE the merge, merge at the reviewed head
(`gh pr merge --merge --match-head-commit <sha>`), and confirm main's CI after. A
different model reviews every change before its PR. Pigeon reads outside text first.
Do not ask the desk for a PR yes/no.
Still to Zig, via ONE desk mail: a change to what pinki is, its scope, or its stance (for
example its no-crypto rule, DESIGN.md §8 Q5). Releases are the loop's own call (Step 5).

## Step 5 — BUILD + RELEASE

Build fixes in worktrees via `/dispatch`, pico first. Use `outlive` during the
weekly. Include the `Bead:` line. A different model reviews each fix before
merge. Review Codex output on Claude (Zig
2026-10-11, #taps `taps-codex-drain-20261011`: keep secondary for orchestrator turns).

The release is the loop's call, not the desk's (Zig 2026-10-11, recorded on aaif-rsi).
After the weekly work, if a change merged since the last tag, decide: cut it or hold it.

Cut a release only when ALL of these hold:
- At least 1 merged change alters behavior the estate can see.
- On pico, `cargo test` must pass on committed `main` through a heavy slot.
  Build that revision with `cargo build --release --locked` in a scratch tree.
- Run every affected estate suite on pico, one heavy slot per suite.
  Follow `/dispatch`. Put the candidate first on PATH inside the slot and check
  which binary resolves. Derive the suite list each time:
  ```bash
  grep -rl --include='test-*.sh' -E '\bpinki\b|promise-gap\.sh|pinki-estate' \
    "$(readlink -f ~/.agents)/agents" | grep -v mutate
  ```
  Rerun only candidate failures with the installed binary on the same
  tree in a fresh slot. Compare the failing cases and errors. A matching
  baseline failure needs its own task. Hold the release on new failures
  or incomplete checks. Start the next one only when
  `python3 ~/.agents/agents/bin/seat-self-pull-headroom.py --hands` exits 0.
- If the release needs a wrapper change, that change is on demesne main and the live checkout
  has it, BEFORE the install. Measured on the v0.4.0 canary: a wrapper that came late turned
  three suites red (dotfiles-xcb08).

A suite that is green on the installed binary and red on the release binary HOLDS the
release. That is a contract break with the estate wrapper (owner: consul). Mail consul the
failing test ids and error line. Record the blocker and continue the pass. Measured
2026-10-11: #16 (missing ledger is an error) turned at least 156 estate tests red in 3
suites (promise-gap 60 then a crash, watchdog 80, molt-gap 16), because the
wrapper reads a fresh ledger before its first write.

Version rule: patch for fixes, minor for new verbs or a changed exit code a caller can
see. At most 1 release per week. To cut one: confirm `scripts/check-readme.sh` is green on
the release binary, bump `Cargo.toml` and `Cargo.lock`, move the
CHANGELOG `Unreleased` entries under the version, commit `:bookmark: vX.Y.Z — <one line>`
on `main`, push an annotated tag `vX.Y.Z` (the release workflow builds the asset), then
`cargo install --path ~/pinki --locked` and confirm `pinki --version`. Mail the desk the
tag as NEWS, not as a gate. Then put the same version in the test VM, where the landing
suites run: `bash ~/.agents/agents/scheduler/gate-pico-pinki.sh` (two versions made a suite red
there only, dotfiles-cpzln). Then change the pinki row of `ubuntu.setup.tsv` in dotfiles: the
version, the commit of the tag, and the sha256 of its codeload archive. Without it a new
server gets the old release (dotfiles-80vken). The check on the next day looks at the estate on it.

## Step 6 — OUTPUTS, every tick

1. A row in `refs/pulse-ledger.jsonl` with `"row":"pinki-steward"`. The proof is `kind:cmd`
   and re-runs a grep over the snapshot. Model: Output 3 in
   `.claude/skills/aaif-radar/SKILL.md`.
   ```bash
   TS=$(date -u +%FT%TZ)
   printf '%s\n' "{\"ts\":\"$TS\",\"row\":\"pinki-steward\",\"outcome\":\"done\",\"proof\":{\"kind\":\"cmd\",\"cmd\":\"grep -q promises_live .local/pinki-audit/<YYYY-Www>.json && grep -q open_overdue .local/pinki-audit/<YYYY-Www>.json\"},\"note\":\"pinki-steward <YYYY-Www> — <headline numbers, participant-free>\"}" \
     >> refs/pulse-ledger.jsonl
   ```
   Replace every `<YYYY-Www>`. Add the row with `git add refs/pulse-ledger.jsonl`, then
   commit and push. A quiet week still logs a row with `"outcome":"quiet"` (no proof needed).
2. A closed `note` bead with participant-free headline numbers. No promise texts, no seat
   names tied to a finding. Close it LAST in the tick. After the close, touch the open
   epic (`bash ~/.agents/agents/lib/bead-claim.sh touch "$CLAUDE_CODE_SESSION_ID" aaif-rsi
   pinki-steward`): the cost report credits no row to a closed bead, so later work on a
   closed note falls to unattributed (harnessd-6xqv1: 42 rows on 2026-11-10).
3. One channel post on #pinki-incorporation, published now. It holds the digest and the Step 2
   feedback ask.

Put only overdue or newly lapsed `owed_to_zig` ids in the one desk mail.
Add the subscription gap from Step 2. Send a needed
decision, a PR gate, or news of a cut release in that same mail when they apply.

## Success measures (week over week)

- Molt-cancelled share goes to 0.
- Violated-then-satisfied goes to 0 once upstream #1 lands.
- Open-overdue stays under 3, with none older than 48 h.
- Every auto-parsed declare gets a receipt.
- More multi-day waits get declared.

## Out of scope

Changing `promise-gap.sh` or the watchdog here (they land through consul). Posting anything on an
AAIF surface (see the hard rule in `CLAUDE.md`). Writing to the ledger: this skill only reads it.
