---
seat: aaif
session: zig-computer
window: aaif
---
# Session handoff — 2026-12-23 80deba86

## State at offboard
- Current branch: main, clean after this note
- Open promises: run `promise-gap.sh open --entity aaif` (two at 18:05 PT: the pinki issue 41 plan and backlog job 15)
- In-flight: one detached test run that mails its result to this seat. No subagents.
- Session cron 4d295589 (daily pinki issue 41 check, 09:23 PT, until 12-29): run CronList; create it again if it is gone
- Dirty files: none
- Markers: `.offboard-pending` cleared by this offboard
- The detail is in the private handoff note of this seat (STATE.md in its ignored private folder): read it first

## What happened this session (bullets)
- Mail read, mail send and the close rule are live; mail urgency and more are ready to land
- RULING (Zig, walk 12-23): the task list of this repo is private, the README says so. Done; aaif-lgyr closed.
- RULING (Zig, walk 12-23): five articles, one each Tuesday from January 5; the January 19 one is ours to draft (aaif-ambassador-program-18o.60). The measurement, an independent recount and the outline are done.
- RULING (Zig, 12-23): no draft goes on the website before his yes, hidden or not. `/camp-publish` Step 2.5 has the new way.
- pinki issue 41: no new feedback on 12-23; PR 42 is ready for Tue 12-29.

## Friction
- A path-limited commit put a file back that was meant to leave git → one-off (the lesson is in memory)
- The worktree-remove guard reads any `rm` in a call that names a worktree as a removal → one-off (split the call)
- A trial run of the board tool wrote the live board → dotfiles-puieu0

## Proposed practices — where each one landed (Step 2.6)
- Previews go through the compendium → written into `/camp-publish` Step 2.5 and `refs/draft-review-surface.md`
- Look in `submissions/_archive/*/SHELVED.md` before pitching a topic again → written into the seat's memory

## What's next
- NEXT: aaif sends consul the landing ask for backlog job 15, promises (dotfiles-irboiz) BY 2026-12-24T22:30:00Z
- When the train of Thu 12-24 lands: the live checks for the mail urgency and the close rule, in the order of the private note
- When Zig's three answers for January 19 arrive (aaif-ambassador-program-18o.61): write the draft

## Warnings / watch-outs
- This repo is public. Names of private repos, machines and mail text stay in the private folder.
- Print no number of the January article that is not in the recount.
