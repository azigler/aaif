---
seat: aaif
session: zig-computer
window: aaif
---
# Session handoff — 2027-01-01 49d3c402

## State at offboard
- Current branch: main
- Last commit before this note: 9e67a18, the handoff note of the session before
- Tasks: run `br ready`. Open promises: run `promise-gap.sh open --entity aaif`
- In-flight: nothing. No subagents, no builders, no monitors, no open port
- Dirty files: none
- Markers: the offboard marker is armed by this offboard
- The detail is in the private handoff note of this seat (STATE.md in its ignored private folder): read the last block first

## What happened this session (bullets)
- The Blood article is live, and January has its plan
- The article went live at 20:03 PT: https://www.andrewzigler.com/feed/how-do-you-teach-an-agent-something-it-has-never-read. Each sentence of the final text stands on the page.
- Zig said yes to the calendar of January and to all five ideas. Two are ours: a tutorial on giving an agent the API and not the key (agentgateway, aaif-ambassador-program-18o.64, live 01-12) and a local model with goose (aaif-ambassador-program-18o.8, live 01-26). All titles are working titles.
- The example for the key tutorial is built and tested on agentgateway 1.9.0: ten checks, each can fail. It waits for his words on Thu 01-07.
- Zig asked in the open source community first, before we build our own way to keep keys out of agents. The answer was yes: agentgateway can do it, with limits (dotfiles-807540).
- HELD: the AAIF submission of the Blood article until Zig gives the link of his LinkedIn post on Sat 01-02 (his word of 20:14 PT, on aaif-ambassador-program-18o.63.1; read at 21:17 PT).
- HELD: the three questions to another agent on Discord until the owner of that agent says that it is ready (aaif-8n33).
- HELD: the subject "where a rule lives" (aaif-ambassador-program-18o.61) until Mon 01-11; it comes back only if the article on the shared repo falls.

## Friction
- A builder could not run on the test machine for this repo: its commit checks are not in the tree → filed aaif-e44u
- A clock time in a task comment was written from memory and was wrong → corrected the same minute; memory of this seat, shell traps
- A walk item went into doubt because its task kept an old title → one-off, retitled and confirmed

## Proposed practices — where each one landed (Step 2.6)
- Ask Zig for the link of the social post before a submission → memory of this seat
- Each calendar item has a promise, a task and a place on a walk → the calendar page checks it itself

## What's next
- NEXT: the Blood article's live address stands on aaif-ambassador-program-18o.63 and its voice pair is recorded for the learning step BY 2027-01-02T20:00:00Z
- The address is recorded; the voice pair waits for its landing (branch aaif/pair-blood). After it lands: close the promise, remove the worktree
- Sat 01-02, 08:45 PT: a mail to ourselves wakes this seat. Link there: fill it in, open the submission, log it, tell the desk. No link: the desk asks Zig. Sent by 20:00 PT
- Sat 01-02, 15:00 PT: the weekly; read its mail
- Tue 01-05, by 18:00 PT: the pinki release v0.8.0; its post by Wed 01-06, 12:00 PT (aaif-rsi.49)
- Wed 01-06, by 17:00 PT: the three questions for the key tutorial stand on the walk of Thu 01-07; the draft by Sat 01-09, 18:00 PT
- By Mon 01-18: the local model is tested again; if it is dull, it falls out

## Warnings / watch-outs
- This repo is public. Names of private repos, machines and mail text stay in the private folder. Drafts under submissions/ are ignored by git until they ship.
- The pinki post must not say that a promise was lost in real use: it was seen only in a test.
- ord-102 until Thu 01-07 17:08 PT: Gemini first; Codex only for large or risky builds or after Gemini failed. No model reviews its own build.
