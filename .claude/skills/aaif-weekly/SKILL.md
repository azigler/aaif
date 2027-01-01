---
name: aaif-weekly
description: Run aaif's headless weekly pass on Saturday at 15:00 PT or on demand. Run radar, pinki upkeep, task triage, monthly floor, housekeeping, tests and reflection. Record a ledger row, one report to this seat and the weekly handoff.
---

# /aaif-weekly — the radar, then close the loop on aaif's own work

Bead `aaif-ub9x` is the spec of record. Zig's words (desk, 2026-10-14): a weekly "close
the loop" pass that cleans up the work in this repo, and "Yeah aaif-radar should become
aaif-weekly and have the triage/housekeeping step". `pulse-aaif-weekly` replaced the
retired radar timer on 2026-10-15, on the same Sat 15:00 PT calendar.

The scheduler runs `~/.agents/agents/scheduler/pulse-headless.sh` in its own session (dotfiles-q08qrf).
`aaif-weekly` is an address. No window opens. Finish with the ledger row
and one report. Record pending decisions and continue without waiting.

Goal: `br ready` stays a list Zig and this seat can trust, and the repo carries no drift.

**The estate ruling on weekly pulses** (Zig, desk window, 2026-10-14 ~21:1x-21:4x PT,
#estate 2026-10-15T04:29Z) binds this pass. Its one written copy is consul's
`~/.agents/agents/skills/pulse/reference/weekly.md` (dotfiles-8fn94); if that file and
this summary disagree, that file wins:
1. "Each seat needs to fully run the loop on all its projects".
2. ALL and ONLY the seat's roster folders. Nothing joins by default: a project joins only
   when Zig adds it to aaif's roster row.
3. Demesne and dotfiles get no weekly pulse.
4. "These weekly pulses ... should also push and close the beads they can, and even
   utilize the garden skill to knock it all out".

**The L2 fixes** (Zig, desk, 2026-10-31 ~18:5x PT, verbatim pick: "Thoroughness floor,
Broken work -> beads, Handoff per window, Evidence + no RO triage"; dotfiles-phnvj; rule
text at demesne 1c31ea2d, `agents/skills/pulse/reference/weekly.md`) bind every run:
1. Thoroughness floor: reopen-scan on each store with its count printed; one dated
   keep/close/fold comment on every bead walked (Step 2). Never defer: a bead that may come
   back closes with `REOPEN-ON:` or `REOPEN-IF:`.
2. Broken work -> beads: every BROKEN, SKIPPED or SUGGESTION item that needs later action
   is a bead in aaif's store, its id quoted in the report, and `beads_filed` on the
   ledger row (Step 6, Step 7).
3. Refresh `refs/session-handoff--aaif-weekly.md` at the weekly address (Step 8).
4. Evidence + no read-only triage: bead triage runs in this write-capable session, never in
   a read-only Codex sandbox (hard rule 7).

Models: `/pigeon-weekly` (~/dovecoted) for the shape. The global `/triage` for each bead
population. Where this file and `/triage` differ, this file wins.

## Paths (absolute, always)

- ROSTER FOLDERS: read live every run, never from this file:
  `jq -r '.seats.aaif | [.home] + (.homes // []) | .[]' /home/ubuntu/.agents/agents/seats.json`.
  It prints `~` paths: expand each with `p=${p/#\~/$HOME}` before any `cd`. On 2026-10-15
  it printed only `~/aaif`, so today Part 2 runs on aaif alone. If Zig adds a folder,
  repeat Part 2 there with REPO set to it; REPORT and the one ledger row stay aaif's and
  list each folder. `~/pinki` is not on the
  roster: Part 1b covers it.
- REPO = `/home/ubuntu/aaif`. Start every Bash call with `REPO=/home/ubuntu/aaif` and use
  `$REPO/...` paths. Shell state does not survive between calls.
- W = `$(date +%F)`: the day, not the week. Two runs in one week shared a file, and the old
  report passed the proof of the new run. Recompute it in every call that needs it.
- LEDGER = `$REPO/refs/pulse-ledger.jsonl`, row `aaif-weekly`.
- REPORT = `$REPO/.local/aaif-weekly/$W.md`. It is private and gitignored, because it can
  quote bead text that names private infra. Next week's run scores it.
- SUMMARY = `$REPO/.local/aaif-weekly/$W-summary.md`, the four-part report of Step 6.

## Hard rules

1. Timer lane: never AskUserQuestion. A decision only Zig can make gets a
   `human:` bead and goes in part 3 of the report (Step 6). Do not wait for an answer.
2. The AAIF hard rules in `CLAUDE.md` hold. This pass never opens, comments on or submits
   anything on an AAIF surface. It never names, ranks or compares other ambassadors in a
   bead, a comment, a commit or the ledger. Nothing from `.local/` goes into a tracked
   file. Close reasons and comments cite bead ids, shas and URLs only.
3. Close with evidence: a merge sha, a live URL that Zig already approved, a closed
   child, or a ledger row. Or close it as STALE (Step 2, item 8), with exactly one
   `REOPEN-ON: YYYY-MM-DD` or `REOPEN-IF: <condition>` line, last in the reason.
   A `:card_file_box:` / `beads: file` commit is NEVER evidence,
   even though `/triage` says to "usually just close" an orphan. "Probably done" stays
   open, with a comment that names the missing evidence.
4. Each bead mutation is its own Bash call. A hook block kills the whole call.
5. A negative is a claim. "0 stale beads" needs a printed positive control (the oldest
   open bead's `updated_at`).
6. Print `AAIF_WEEKLY_RESULT=<verdict>` as the last line on every path:
   `ok:acted:<n actions>:<n decisions>`, `ok:quiet`, `partial:radar:<why>`, `blocked:<step>:<why>`,
   `failed:<step>:<why>`.
7. Bead triage runs in THIS session, which can take the `br` write lock. A read-only Codex
   sandbox cannot take the lock or record decisions: never hand it triage. If triage could
   not run in a writer, report it as SKIPPED (with a bead, Step 6) until its receipts land.
8. Never `br defer`. A bead that should come back later closes with a REOPEN line (rule 3);
   `reopen-scan` brings it back.

## Who may do what

| Change | Who decides |
|---|---|
| Close a bead whose work landed (evidence in the close reason) | aaif acts |
| Fold an exact duplicate into the older bead (`-r "duplicate of <id>"`) | aaif acts |
| Close a stale bead with a `REOPEN-IF: <condition>` line (Step 2, item 8) | aaif acts |
| Dispatch a buildable bead to a builder, at most 2 a run (Step 4b) | aaif acts; aaif merges after a different-model SHIP |
| Release a stale `in_progress` claim back to `open` | aaif acts |
| Add a `waits-for` edge, or close on a dated trigger with `REOPEN-ON: <date>` (never `br defer`) | aaif acts |
| Move a priority by one step, with a one-line comment saying why | aaif acts, at most 5 a week |
| Close a `submission:` bead. A draft, or a piece waiting at the submit gate, stays open | aaif acts only on a live URL Zig approved; else Zig |
| Close an `idea:` or `submission:` bead as won't-do on its merits, or change a month's anchor | Zig, via the desk |
| Close a P1 `human:` bead (title prefix: a decision filed for Zig) | Zig, via the desk |
| Anything on an AAIF surface | Zig, every time (CLAUDE.md hard rule) |

## Step 0 — before Part 1

```bash
# Cost attribution (aaif-7zy1): put the tick on a bead BEFORE any other work, so its first
# model calls are not unattributed. 18o.4 is the cadence bead this pass checks.
bash /home/ubuntu/.agents/agents/lib/bead-claim.sh touch "$CLAUDE_CODE_SESSION_ID" \
  aaif-ambassador-program-18o.4 aaif-weekly-tick
REPO=/home/ubuntu/aaif; W=$(date +%F); mkdir -p "$REPO/.local/aaif-weekly"; cd "$REPO" || exit 1
git status --short | tee "$REPO/.local/aaif-weekly/$W-dirty-before.txt"
```

A non-zero exit from the touch line is a defect to name in the report, not a reason to
stop the pass.

Files listed there were dirty BEFORE this pass. They are not this pass's to commit.

The store moved to the bd server on 2026-12-22. The router supports
`br count`, `br orphans` and `br epic close-eligible --dry-run` (dotfiles-2nbrwd).
It refuses `br sync`. Exit 75 means unavailable. Report the failure and
continue independent checks. Never commit or publish the private task
list or an export (Zig 2026-12-23, aaif-lgyr).

## Part 1 — the radar

Run `/aaif-radar` in full, in its autonomous mode: the scan, Output 1 (the private report
in `.local/radar/`) and Output 2 (the closed `note` bead). Three overrides inside this pass:

- **Skip radar's Output 3.** Do not write an `aaif-radar` ledger row. The `aaif-weekly`
  row (Step 7) carries the radar result.
- **No commits in Part 1.** Create and close the note in the private store.
  Leave scorecard changes to both submission ledgers for Step 7's commit.
- **Notify goes through Step 6.** A notable radar finding that needs Zig's decision goes in
  the report, plus the P1 `human:` bead radar's Notify section shapes (a menu).
  News with no decision goes in the ledger note. This seat sends no push itself.

If the radar fails (for example, the private repo is unreachable), record
`radar: failed:<why>` in REPORT and continue with Part 1b and Part 2.
The ledger row then says `"outcome":"partial"`, with the failure in its note.

## Part 1b — pinki

Since 2026-12-24 (Zig, "Yes, 9 runs", dotfiles-siewqe) the pinki upkeep has no timer of its
own. Read `.claude/skills/pinki-steward/SKILL.md` and run its Steps 0 to 6, with two overrides:

- **Its commit waits for Step 7.** Write its own `pinki-steward` ledger row, which has its own
  proof, and commit that with this pass's row.
- **Its findings go in Step 6's report.** It sends no mail of its own. Its post on
  #pinki-incorporation stays.

A failure here is `pinki: failed:<why>` in REPORT, and Part 2 goes on. When a release is due and
the suites do not fit, record the release task and next owner. Continue the pass.

## Part 2 — close the loop

### Step 1. Snapshot (before)

```bash
REPO=/home/ubuntu/aaif; cd "$REPO" || exit 1
set -eo pipefail
br stats
n() { br count --status "$1" --json | jq -e '.count | numbers'; }
opened=$(n open)
working=$(n in_progress)
ready=$(br ready --limit 0 --json | jq -e 'arrays | length')
echo "before: open=$opened in_progress=$working ready=$ready"
```

Write the `before:` line into REPORT exactly as printed. Part 1's note bead is already in
these counts. Read the newest older REPORT, if one exists, for Step 7's score. Never treat it as current state.

### Step 2. Walk the populations (the global `/triage`, Step 2)

First, the reopen scan, on EACH roster bead store (today only aaif's):

```bash
REPO=/home/ubuntu/aaif; ~/.agents/agents/bin/reopen-scan --root "$REPO"
```

Print each store's `REOPEN_SCAN_RESULT=` line into REPORT. A scan that errors or prints no
result line is `COULD-NOT-EVALUATE` for that store, never zero. Review every DUE result
(reopen it, or re-close it with a new date and a comment why) and every CONDITION result
(has the condition happened?). Fix every NONCONFORMING one: `br reopen`, then re-close with
the same reason and one standard REOPEN line at the end.

Every bead walked in the populations below gets ONE dated comment, its own Bash call:
`[aaif-weekly <PT date>] keep|close|fold: <reason>`. A `keep` names the live owner or
blocker; a `close` names its evidence. A pass with no disposition comments is not bead
triage. `defer` is not a disposition here (hard rule 8).

Cap: walk at most the 10 oldest items in each population. Put the rest in REPORT as next
week's first items. In this order:

0. `br ready`: confirm each ready bead is still live and still ready.
1. `br list --status in_progress`: a claim with no commit or comment in 7 days is a
   zombie. Release it to `open`, or comment why it is still live.
2. Run `br orphans --json` once per store. Exclude filing commits by
   `latest_commit_message`. Verify the landing before closing any match.
3. `br stale --days 14`: close (rule 3), fold, add an edge, or keep with a reason.
4. `br blocked`: confirm each blocker is real and still open.
5. Run `br epic close-eligible --dry-run`. Check each candidate against its
   goal and close verified epics individually. The router refuses bulk close.
6. Duplicates: compare open titles within every title prefix (`br list --limit 0 --json | jq -r
   '.issues[].title'`, grouped by the text before the first colon). Fold only exact
   duplicates. Near-duplicates get a comment that links them.
7. Re-rank: read the open P1 list. A P1 with no activity in 21 days is a candidate to
   move to P2. Move at most 5, each with a comment that says why.
8. Close the stale (estate ruling, point 4). A bead with no activity in 30 days closes as
   stale UNLESS it is: a `submission:`, `cadence:` or `human:` bead; a `decision` or
   `note` type; an epic with open children; `in_progress`, `deferred`, the source of a
   `waits-for` edge, or a blocker of any open bead (`br dep tree <id>`); or a bead that
   quotes a Zig ruling (test: `br show <id> | command grep -E 'Zig[ ,(]+20[0-9]{2}-'`; a hit
   excludes it). An `idea:` bead may close as
   stale: the ruling covers it, and the `REOPEN-IF:` (or `REOPEN-ON:`) line keeps it
   findable. The close:
   `br close <id> -r "$(printf 'stale: no activity since <date>.\nREOPEN-IF: <the condition that makes it live again>')"`
   (the bead-close-reopen hook reads the `REOPEN-IF:` line, on its own line, exactly once).
   Write a real condition, not "if needed". Stale closes are capped at 10 a run, oldest first.

### Step 3. The monthly floor

The floor is one public, project-tied contribution per month (`CLAUDE.md`, Cadence).
Part 1 already runs the floor guard (radar's floor block). It checks the
`floor-ruled-<YYYY-MM>` label, so it never asks Zig again about a month he has ruled on.
Do NOT run a second guard here. Copy radar's `floor:` result into REPORT. Its menu, if
it files one, goes in Step 6's report. If Part 1 failed, run radar's floor block alone. If that fails too (it needs `gh`), record
`floor: unknown` in REPORT and raise no question for it.

### Step 4. Housekeeping

- Run the aaif index-vs-disk lint (`.claude/skills/housekeeping/SKILL.md`, the bash
  block). Fix drift on the spot, and record each fixed path for Step 7's commit.
- Run `bash ~/.agents/agents/bin/heavy bash bin/test-all.sh`: it goes to pico (about 30 s).
  Then run each file that it names as `slow, not run` here, one call each, because it needs a
  part of this server: `JOB_SLOT_NO_PICO="<the reason in the file's slow line>" bash
  ~/.agents/agents/bin/heavy bash <file>`. Give each call a 10 minute limit: the browser test
  first waits for a low load. Copy the `AAIF_TESTS_RESULT=` line and each slow result to REPORT and the
  RAN part of the report. File a task the same day for each `FAILED` test. A `TIMED OUT`
  line or a missing result is SKIPPED, not red: name it in RAN.
- Dirty files from Step 0 are not this pass's. Do not commit them. List them in REPORT.
- `git worktree list` and `git branch --merged main`: remove a merged worktree or branch
  that this seat created. Leave any other seat's work alone.
- `git ls-files .local | wc -l` must print 0. Nonzero is a leak: stop, and report it as
  `blocked:housekeeping:local-tracked`.
- Report handoffs older than 14 days while tasks moved. The headless run
  owns only `refs/session-handoff--aaif-weekly.md` (aaif-1i4t,
  `refs/.handoff-per-window`). Leave the main seat's note alone.
- Units live: for each schedules row in aaif's roster entry,
  `systemctl --user is-enabled <unit>.timer` must print `enabled`, and `systemctl --user
  list-timers <unit>.timer` must show a NEXT time. A row with no live timer, or a live
  aaif timer that no row names, goes to consul as one mail.

### Step 4b. Knock it out (the garden's dispositions)

Follow weekly.md Step 7g and Garden. Handle friction first and give each
item a disposition. Count each state and the carry in RAN. Check headroom
before each start. Claim eligible work once, at most two builds per run.
Use `~/.agents/agents/bin/outlive` with `/dispatch`, pico first. Record
the label and landing request on the task. Exclude AAIF actions and private
material. A different model reviews the work. aaif lands on SHIP and
closes with the merge SHA. Leave time for Step 4c.

### Step 4c. The weekly self-cut — every run

**Make no soul edit** (Zig 2026-12-26, dove-i5gp: "Yes, pigeon keeps all"). Skip step 8b of
weekly.md, also while its text still asks for it: no edit, journal, memory or changelog under
`~/souls`. The row's object is `"soul":{"kept_by":"pigeon"}`. A lesson about how this seat
sounds goes to pigeon by mail.

Run the rest of weekly.md Step 8 in this session: 8a, 8c, 8d and the
weekly self-cut (Zig 2026-11-06, dotfiles-h97ah, dotfiles-cs3bl, wired
2026-11-07, dotfiles-kzicl). Use `~/.local/state/harness/seat-card/aaif.txt`
and measure missing values as directed. Include before and after measurements,
proposals and any cap warning in RAN. Save the full
`reflect`, `soul` and `self_cut` objects together as WEEKLY JSON for Step 7.
Use only public-safe evidence references in the ledger. Keep private details in REPORT.

### Step 5. Leak check before any commit

Run it after the ledger row is appended (Step 7), against what is already pushed, so it
covers everything this pass changed:

```bash
REPO=/home/ubuntu/aaif; cd "$REPO" || exit 1; git fetch -q origin
git diff -U0 origin/main -- . | command grep -n -E '^\+.*\.local/' || echo "leak-check: diff clean"
tail -1 refs/pulse-ledger.jsonl | jq -r .note | command grep -n '\.local/' || echo "leak-check: ledger note clean"
```

The ledger row's `proof` names `.local/aaif-weekly/` on purpose; only its `note` is
checked. Also read the added lines yourself for any other ambassador's name or handle. A hit
means: edit the comment or close reason, then re-run.

### Step 6. The report — EVERY run (Zig, 2026-12-31, `dotfiles-5jcgfn`)

Every run ends with ONE report, even a quiet run. The run does not mail it itself. Zig, 2026-12-31:
"it might make more sense for those weeklies to just report directly to their owners, who
can then report up to the desk if they need to escalate or report things." This replaces
the desk mail of Ruling 4 (2026-10-16); its four parts stay, in this order:

1. **RAN:** what the run did and how it went. Name anything skipped or broken. Give the
   self-cut before and after numbers and each waiting merge proposal (Step 4c).
2. **SUGGESTIONS:** things to do next.
3. **QUESTIONS FOR ZIG:** each decision only Zig can make, with a recommendation and a
   default; or "none".
4. **NOTES:** anything else about the run.

Before you write it, file a bead in aaif's OWN store for every BROKEN, SKIPPED or SUGGESTION
item that needs later action (a `human:` bead when Zig must rule), and quote each bead id
beside its item in the report. A later action written only in prose is lost. Count them:
that number is `beads_filed` on the ledger row (Step 7); write 0 explicitly when no later
action remains. Never file another seat's work in aaif's store: mail that seat instead.

The body stays participant-free (no other ambassador named); radar specifics stay in the
private report. Write the four parts to SUMMARY.

**The last message of the run is the delivery.** `pulse-headless.sh` mails it to this seat,
signed `pulse/aaif-weekly`, cut at 1500 characters. So keep the last message below 1500
characters: the verdict, each question for Zig with its bead id, each broken item, and the
full path of SUMMARY. Do not send it with `post.sh` too.

**The seat in its window reads that mail and SUMMARY.** It mails the desk only what needs
Zig. On a run by hand in the window, the seat does this itself at the end.

### Step 7. Report, ledger, commit

- Score last week: each question for Zig, accepted, declined or not yet answered.
- Repeat the Step 1 snapshot with `after:` in place of `before:` and write it to REPORT.
- REPORT also lists each action with its bead id and the evidence used, and the radar
  result from Part 1 and the pinki result from Part 1b.
- Append one weekly row. In the same shell set NOTE (participant-free results),
  OUTCOME (`done`, `quiet` or `partial`), BEADS_FILED (Step 6) and WEEKLY
  (Step 4c). If the prompt alone carries PULSE_INJECTION_ID, copy it exactly.

  ```bash
  REPO=/home/ubuntu/aaif; W=$(date +%F); cd "$REPO" || exit 1
  set -eo pipefail
  file=".local/aaif-weekly/$W.md"
  grep -q '^before:' "$file"
  grep -q '^after:' "$file"
  jq -nec --arg ts "$(date -u +%FT%TZ)" --arg file "$file" \
    --arg note "${NOTE:?}" --arg outcome "${OUTCOME:?}" \
    --argjson bf "${BEADS_FILED:?}" --argjson weekly "${WEEKLY:?}" \
    --arg i "${PULSE_INJECTION_ID:-}" '
      $weekly | {reflect,soul,self_cut}
      | select([.reflect,.soul,.self_cut] | all(type=="object"))
      | select(($bf|type)=="number" and $bf>=0 and $bf==($bf|floor))
      | . + {ts:$ts,row:"aaif-weekly",outcome:$outcome,beads_filed:$bf,note:$note,
             proof:{kind:"cmd",cmd:("grep -q ^before: "+$file+" && grep -q ^after: "+$file)}}
      + (if $i=="" then {} else {injection_id:$i} end)' >> refs/pulse-ledger.jsonl
  ```

  A quiet week logs `quiet`. A failed radar logs `partial`.
- Run Step 5. Then commit by explicit path (never `.beads/`, see Step 0):
  `refs/pulse-ledger.jsonl`, both submission ledgers if radar changed them,
  the Step 4 fixes and the Step 8 handoff (prepare it before committing). Subject
  `:broom: aaif-weekly <YYYY-Www>: <n> closed, <n> folded`, trailer `Bead: aaif-ub9x`.
  Push. On rejection: `git fetch origin && git merge --no-edit origin/main`, then push
  once more. Never stash.
- Print `AAIF_WEEKLY_RESULT=...` after Step 8.

### Step 8. Weekly handoff

Follow weekly.md, Final step, even on a quiet run. The scheduler supplies
`HANDOFF_WINDOW=aaif-weekly`. Resolve the path before writing:

```bash
REPO=/home/ubuntu/aaif; cd "$REPO" || exit 1
. ~/.agents/agents/lib/handoff-path.sh || exit 1
[[ ${HANDOFF_WINDOW:-} == aaif-weekly ]] || exit 1
note=$(handoff_path .) || exit 1
[[ $note == ./refs/session-handoff--aaif-weekly.md ]] || exit 1
printf '%s\n' "$note"
```

On a mismatch, stop the handoff and report the error. Never write the
main seat's note. Include the verdict, next owners, tasks touched and the
path of SUMMARY. Preserve the seat header with `handoff_stamp_seat`. Commit
the note by explicit path with Step 7. Then give the last message of Step 6
and end the session.

## Budget

About 60 minutes for all parts. A pass that needs more is doing too much. Put the rest
in REPORT as next week's first items.

## Out of scope

The demesne side of this pulse: the `pulse-aaif-weekly` unit pair and its `seats.yml` row
are consul's, and harnessd's manifest loop entry is warden's.
