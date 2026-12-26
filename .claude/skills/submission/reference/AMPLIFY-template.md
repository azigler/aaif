# AMPLIFY.md — the amplification-tracking convention

Keep one `AMPLIFY.md` per submission. Record the verdict from `/amplify`
step 3. Zig posts manually and fills in the live URL, date and engagement.

## Fields (what every AMPLIFY.md records)

| Field | Meaning |
|---|---|
| Draft copy | Path to the draft post file(s) in the folder (e.g. `LINKEDIN-POST.md`); voice = `/zig-voice` |
| Posted URL | The live post URL — `TBD` until Zig posts (never auto-filled) |
| Posted date | `YYYY-MM-DD` the post went live — `TBD` until posted |
| Tags applied | Record the handle and hashtags used per `/amplify` step 2 |
| Badge included | Whether the ambassador badge was attached (`refs/brand/`) |
| Engagement snapshot | reactions · comments · reposts, with an as-of date — `TBD` until captured |
| Stands alone? | The verdict from `/amplify` step 3 — **defaults to `no`**; `YES → pulse row` is earned, not assumed. Run the ladder there, record it here |

## Unknowns are `TBD`, never guessed

A posted URL, a date, or an engagement count that isn't known yet is written
`TBD` — never invented. Backfilling an already-shipped piece captures only what
the folder's records actually prove; everything else stays `TBD` for Zig to fill.

---

## Template (copy into `submissions/<YYYY-MM>-<slug>/AMPLIFY.md`)

```markdown
# Amplification — <submission title>

> Per-submission amplification record (pipeline step 8). Drafting: `/amplify`.
> **Posting is Zig's, never automated** — `TBD` fields wait for the live post.

## The piece being amplified
- Submission: <title> (<format> · <project(s)>)
- Public URL: <url>
- Logged in SUBMISSIONS.md: <yes — ledger row | pulse row | no>

## Posts

### <platform> — <draft | posted | TBD>
- Draft copy: <file in this folder, e.g. LINKEDIN-POST.md>  (voice: /zig-voice)
- Posted URL: <url | TBD>
- Posted date: <YYYY-MM-DD | TBD>
- Tags applied: <handle and hashtags used per /amplify step 2>
- Badge included: <yes | no | TBD>
- Engagement snapshot (as of <YYYY-MM-DD>): reactions <n> · comments <n> · reposts <n>  | TBD
- Stands alone as its own contribution? (verdict from /amplify step 3 — default no) <no — announcement | candidate — Zig's call | YES, 5-pt pulse thread → SUBMISSIONS.md pulse table>

## Standalone determination
<Record the verdict from /amplify step 3 and why — the default is NO. Name what
the post carries on its own, or what's missing. Pure promotion is not a 5-pt
floor; it's a rejection (see /aaif-review, "Amplification without substance"),
so it is not submitted at all. If YES: its own row in the SUBMISSIONS.md
pulse-contributions table and its own gated submission.>
```

## See also
- `/amplify` (`.claude/skills/amplify/SKILL.md`) — drafts the copy + runs the
  standalone question, then STOPS for Zig.
- `refs/program/brand-and-social.md` — tags, badge, post formats.
- `refs/program/voice-and-posting-examples.md` + `/zig-voice` — the voice.
- `SUBMISSIONS.md` — the pulse-contributions table (where a standalone thread lands).
