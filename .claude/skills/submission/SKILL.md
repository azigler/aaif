---
name: submission
description: End-to-end pipeline for producing ONE AAIF ambassador contribution — pick, research, build, verify (anti-slop gate), publish, submit, log, amplify. Use when starting or advancing a submission, or when the monthly cadence floor needs a contribution.
metadata:
  author: Andrew Zigler
  organization: independent (AAIF Ambassador)
  version: "1.0"
---

# /submission — produce one AAIF contribution end-to-end

One run = one shippable contribution = one `submission:` bead = one folder under
`submissions/<YYYY-MM>-<slug>/`. Drive the eight steps in order. Don't skip the
verify gate.

## When to fire

- Andrew says "start a submission" / "let's ship this month's piece" / names an
  idea to build.
- The monthly cadence guard (`cadence:` bead) shows the floor is unmet.
- An opportunistic opening appears (e.g. a good-first PR in public-agents).

## Prereqs

- Read `refs/program/strategy-top-ambassador.md` (selection) and the relevant
  `refs/projects/<project>.md` (grounding) before building.
- **Also consult `.local/`** — it's a private (gitignored) reference folder
  holding the authoritative source docs + the Asana planning-hub IDs. Read it for
  grounding; never republish or quote its contents. (See CLAUDE.md "`.local/` is
  a private reference folder.")
- Know the AAIF submissions-repo URL + the "Ambassador Contribution Submission"
  issue template (from onboarding / Ambassador Discord). GitHub handle: `azigler`.

## The eight steps

### 1. Pick
Choose from the `idea:` backlog (`br list`) balancing **project / format /
leverage** (heuristics in the strategy doc). Use `/randomize` to avoid collapsing to
the modal choice. Promote the chosen idea: create/convert a `submission:` bead
with the format, project tie-in, leverage thesis, and acceptance bar ("what makes
this useful to a developer"). `br update <id> --status=in_progress`.

### 2. Research
Ground it in `refs/projects/<project>.md`. **Re-verify current facts** against
the live repos — they move fast; the briefs carry accuracy flags. Fold anything
new back into refs (the archive is a deliverable). For a heavier dig, dispatch a
read-only research agent or use `/research`.

### 3. Build
Run `bin/submission-init <YYYY-MM> <slug> [--title "<title>"]` to create
`submissions/<YYYY-MM>-<slug>/`, then produce the artifact:
- **Written work.** Start with Zig's words. Draft each article with its social
  post (Zig, 2026-12-24). Use `/zig-voice` and `/amplify`. Keep AAIF vendor-neutral
  with at most one closing LinearB link. Follow the "Long-form rules" in
  `refs/program/voice-and-posting-examples.md` (Zig, 2026-10-17). Get two
  independent model grades on long drafts. Pigeon reads all outside text,
  including both drafts, before Zig reviews it.
- **talk / conference** → `/cfp` (proposal) then `/talk` (deck + script). Target
  AGNTCon / MCPCon.
- **code / recipe / skill PR** → build + test it. For `public-agents`, author in
  the **Agent Skills `SKILL.md` format** (this file is an example) — copy-adapt
  from Andrew's existing skills. For goose, recipes are YAML.
- **video / livestream** → script and record. Hold publication for Step 5.
- any **web/UI** deliverable → `/impeccable`.

### 4. Verify — the anti-slop gate (NON-NEGOTIABLE)
*"Agents are collaborators, not accountability shields."* Before anything ships:
- Run it / test it. Code and instructions must actually work.
- Facts + project names correct (cross-check `refs/projects/*`).
- Reflects Andrew's real understanding/usage; generated text reviewed & edited.
- It genuinely helps a developer.
- **Run `/aaif-review`** to score-check *before publishing* (while the artifact is
  still editable): confirm the highest legitimate type + predicted points, and shape
  it for verifiability — visible publish date, authorship = `azigler`, one specific
  AAIF-project anchor — so the automated reviewer lands `confidence: high` with no
  human review.
- `/scrutinize` substantial pieces (adversarial "disprove done"); `/handoff` as
  the final check. **Andrew signs off.** If it can't pass, it isn't done.

### 5. Publish
Get Zig's explicit approval for this piece before any publication or AAIF
action. For andrewzigler.com, prepare the article and post with `/camp-publish`.
az3 owns the preview, final build and publication. Keep drafts off the site
and out of the vault, even hidden (Zig, 2026-12-23). Record the live URL.

### 6. Submit
Use `/aaif-review` to draft the "Ambassador Contribution Submission" issue.
Include `azigler`, the URL, related AAIF projects and review notes. Have
pigeon read it first. **Stop and review it with Zig.** Only his explicit
yes to this submission permits opening the issue in the AAIF Ambassador
submissions repository. Each AAIF post, comment or follow-up needs its own
review and yes. Answer requests for details in the issue after that approval.
Submit early because late entries do not update prior months.

### 7. Log
Add a row to `SUBMISSIONS.md` (title, format, project, URL, status), AND the same
contribution as one line in `SUBMISSIONS.jsonl` (`shipped` = the public publish date,
YYYY-MM-DD; update `status`/`approved`/`points` when AAIF scores it). The JSONL is the
machine ledger (desk 2026-11-23, dotfiles-eoxfr). Run
`bash tests/submissions-ledger/run.sh` to check URLs and totals. **Also note it
on the `cadence:` bead** (`aaif-ambassador-program-18o.4`), which the weekly
`/aaif-weekly` pass reads for the monthly floor. The Asana recurring task is retired
(Zig 2026-10-16, sep26-rkw); its history stays in the Asana archive.
Capture the scorecard/points when AAIF approves. Close the bead (`/commit` with
the bead trailer; one bead = one commit). Update running totals.

### 8. Amplify
Use `/amplify` to finalize the post, the standalone verdict and `AMPLIFY.md`.
Pigeon reads the final text first. Zig posts manually. Each standalone
submission goes through Step 6 again.

## Done when

The artifact is public, the submission issue is open, `SUBMISSIONS.md` has the
row, the bead is closed, and the post is up. The monthly floor is met (or
exceeded).

## Anti-patterns

- Shipping unverified agent output (the cardinal sin).
- Generic "agents are the future" content with no specific project tie-in.
- Letting the artifact sit unpublished/unsubmitted — it only counts when shipped.
- Forgetting the social amplification (free engagement + a possible extra contribution).
