---
seat: aaif
session: zig-computer
window: aaif
---
# Session handoff — 2026-12-24 bf142d2a

## State at offboard
- Current branch: main, clean after this note
- Open promises: run `promise-gap.sh open --entity aaif` (two at 14:15 PT: the pinki issue 41 plan and backlog job 33)
- In-flight: one detached test run that mails its result to this seat. No subagents.
- Session cron 800ae11c (daily pinki issue 41 check, next Fri 12-25 09:53 PT, until 12-29): run CronList; create it again if it is gone
- Dirty files: none
- Markers: `.offboard-pending` cleared by this offboard
- The detail is in the private handoff note of this seat (STATE.md in its ignored private folder): read it first

## What happened this session (bullets)
- Twelve old tasks closed, two backlog jobs built, and channel posts will wake only the seats they name
- RULING (Zig, walk 12-24 about 14:10 PT): the January 19 article is "My point, but no numbers". On aaif-ambassador-program-18o.61.
- RULING (Zig, 12-24): every article comes with its social post; his words come first, agents carry them. The published AAIF articles are no source for his voice.
- RULING (Zig, walk 12-24, "Yes, 9 runs"): the pinki upkeep is Part 1b of `/aaif-weekly`, with no timer of its own. Done.
- Three unused skills became reference pages (`refs/brand/`, `refs/program/`, `refs/research-paper-pipeline.md`).
- A page on how Steve Yegge works with agents is on the compendium: he writes, the agents check.
- pinki issue 41: no new feedback on 12-24; PR 42 is ready for Tue 12-29.

## Friction
- A builder run was called failed because of scratch files that it could not delete → one-off (looked at, removed)
- A shell variable with a list is one word in zsh, so a test runner started with one wrong name → one-off (in the private note)
- Each post on a shared channel woke every member → dotfiles-gm9p90

## Proposed practices — where each one landed (Step 2.6)
- Save the exact draft that Zig is sent, at the moment of sending → written into the seat's memory and the private note; orator's new voice guide has it too
- A pinki release also goes to the test VM → written into `/pinki-steward` Step 5

## What's next
- NEXT: aaif closes its tasks of train D with evidence and runs the live checks BY 2026-12-25T02:00:00Z
- The landing ask for backlog job 33 when its last suite is green (dotfiles-64cxsv)
- The draft of the January 19 article and its post (aaif-ambassador-program-18o.60)

## Warnings / watch-outs
- This repo is public. Names of private repos, machines and mail text stay in the private folder.
- The January article prints no size of Zig's setup and no count of our runs.
