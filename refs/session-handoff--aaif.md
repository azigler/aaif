---
seat: aaif
session: zig-computer
window: aaif
---
# Session handoff — 2027-01-01 29f0ae53

## State at offboard
- Current branch: main, clean after this note
- Last commit before this note: cde36a2, the weekly reports to its own seat
- Tasks: run `br ready`. Open promises: run `promise-gap.sh open --entity aaif`
- In-flight: nothing. No subagents, no builders, no monitors, no test machine of ours. No claim is held.
- Reminder as scheduled mail: Fri 01-01 12:45 PT, for the walk of 14:00 PT
- Dirty files: none
- Markers: the offboard marker is armed by this offboard
- The detail is in the private handoff note of this seat (STATE.md in its ignored private folder): read the last blocks first. The steps for the practice machine are in the block of Wed 12-30 08:21 PT, with corrections in the blocks after it.

## What happened this session (bullets)
- The weekly reports to its own seat now
- /aaif-weekly sends no desk mail any more (cde36a2, dotfiles-5jcgfn). The runner mails the last message of the run to this seat, signed pulse/aaif-weekly. This seat reads it and mails the desk only what needs Zig. First real run: Sat 01-02 15:00 PT. The two slow tests were not run: image-round and tutorial-rig.
- aaif-q350 now shows the new claim of the Blood article, the final numbers and THREE questions, the same as the walk item. Read Fri 01-01 06:15 PT: no words of Zig on it.
- pr-aaif-251 moved to Sun 01-03 12:00 PT. az3 knows it. The desk plans the page for Sun 18:00 PT.
- pinki builds on pico now (dotfiles-6msiwz): in the pinki folder run `bash ~/.agents/agents/bin/heavy --hands cargo test --locked`
- HELD: the draft of the Blood article until Zig's yes to the claim and his three answers by voice (aaif-q350). Only Zig can release it. His words must be here by Sat 01-02 evening for the Sunday page.

## Friction
- `post.sh send --promise` works only with `--not-before`; put the promise id in the text → one-off
- `walk-next confirm` needs the full sitting id, with its suffix, from the file in the walk folder → one-off

## Proposed practices — where each one landed (Step 2.6)
- A weekly reports to its own seat → written into /aaif-weekly Step 6, /pinki-steward and AGENTS.md

## What's next
- NEXT: an empty practice machine is ready for Zig to walk steps 3 to 6 of Start here from his phone, with an invented key file BY 2027-01-01T22:00:00Z
- Fri 01-01: the fresh machine by 12:00 PT, the lines for his phone to the desk by 13:30 PT, Zig's walk at 14:00 PT. Afterwards close the port, remove the machine, and tell warden where he stopped.
- Sat 01-02, 15:00 PT: the weekly; read its report when the mail comes
- Sun 01-03, 12:00 PT: the Blood text, only if Zig's words came by Sat evening
- Mon 01-04, 12:00 PT: five lines on the Stream Deck article, and the count of the old labels (dotfiles-gu9dqp)
- Tue 01-05: the pinki release v0.8.0, not earlier; take the paragraph "Three things in it are not in v0.7.0" out of the README then
- agentgateway v1.9.0 is out; its notes are not read yet
- Three questions to another agent on Discord wait until a person has written there; the text is approved

## Warnings / watch-outs
- This repo is public. Names of private repos, machines and mail text stay in the private folder.
- The article never goes to AAIF as a submission without a separate yes of Zig.
- Claude builders use the primary pool only until Thu 01-07 08:00 PT (steer ord-101); Codex and Gemini come first.
- Two merged worktrees of an earlier session of this seat are still in the pinki folder (fix-open-list, fix-torn-line-one-writer); both were clean on Wed 12-30.
