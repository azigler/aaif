---
name: aaif-review
description: Score-check an AAIF ambassador contribution BEFORE it's submitted — classify its highest legitimate type, predict points, run the verifiability conformance checklist (so the automated reviewer lands high-confidence with no human review), flag rejection risks, and draft the [Submission] issue body. STOPS at the submit gate (never posts). Use before publishing/submitting any contribution, or to vet a LinearB/DI artifact as a candidate.
metadata:
  author: Andrew Zigler
  organization: independent (AAIF Ambassador)
  version: "1.0"
---

# /aaif-review — conformance + score check before submitting

AAIF scores contributions with an **automated reviewer** (a goose agent) that reads
your public artifact, classifies it, verifies a handful of signals, and writes a
**scorecard JSON** with the points. This skill makes a contribution pass that reviewer
**cleanly, at the highest legitimate score, the first time** — then drafts the
submission issue and **stops** for Zig to send.

It's the conformance gate `/submission` calls at its **verify** (step 4) and
**submit** (step 6) steps. It's also independently invocable: *"score-check this
before I publish."*

## When to fire

- Before publishing an artifact — so you can still shape it to score better.
- Before submitting — to draft the issue body and confirm conformance.
- To vet a **LinearB / Dev Interrupted** piece as a candidate (see the lane below).
- Called by `/submission` at steps 4 and 6.

## The one law: TYPE is the only points lever

Points are a **pure function of the contribution's detected type.** Depth, length,
polish, and tagging more projects do **not** add points. You move the number only by
legitimately landing a **higher type** — never by mislabeling (the agent verifies), and
never by underselling a piece that genuinely is the higher type.

### Type → points

**Firm baselines:**

| Type (`detected_type`) | Points | What it is |
|---|---|---|
| `social_thread` | 5 | a substantive thread/post with developer value W38: a post with a short embedded screen recording of a concrete first-use workflow clears the *more-than-promotion* bar. |
| `community_help` | 5–15 | answering/supporting in community channels (scope-scaled). **W40: first observed, n=1 at 10** (a public GitHub Discussions thread on a third-party agent framework about its AAIF interoperability, tagged with 5 projects, high confidence). Treat 10 as the observed mid-rung. **W48: n=2, 15 observed** (mentoring at an AAIF event, two project tags, no extra for the second project). 5 is unobserved |
| `blog_post` | **5 / 15** | a written explainer / case study / opinion piece — **the rung depends on project tie, see below**. Also the landing type for a **whitepaper** (W37: an aaif.io authz whitepaper scored 15 — *"explanatory rather than step-by-step"*) and for a **newsletter issue** with one substantive project section (W37: 15 per issue, scored on the AAIF section only). Also the landing type for a **research paper** (W47: a DOI preprint with a measured finding scored base 15; staff lifted it to 30 as a one-off, saying the categories do not cover research papers and the base stays 15). **Predict 15**; never predict the lift |
| `short_technical_video` | 15 | a short focused technical video |
| `tutorial` | 20 | a **step-by-step, reproducible** how-to (the key upgrade over blog) |
| `podcast_guest` | 20 | a podcast appearance **W38: the HOST of an interview with a project maintainer also scores 20** (n=1, high confidence) — the host-vs-guest risk did not bite. |
| `meetup_talk` | **20 / 25** | a talk given at a meetup — **two live rungs (W35: the 20-rung solidified n=8, alongside n=14 at 25, both active in the same month)**. Observed split: user-group / community-session / casual-online venues land **20**; established meetups and flagship community events land **25**. Predict **20** conservatively for community-event sessions; claim 25 only with strong meetup evidence |
| `livestream` | 25 | a live technical stream |
| `conference_talk` | 30 | a talk at a conference (verifiable session page). A listed **panel seat** is 30 (W36) only when the session page or recording shows project substance: W48, a panel seat whose posts showed no session substance scored base 30, total 10; **co-speakers** on one session are each credited 30; the **same talk repeated at a different verifiable conference is a new 30** (W37) |
| `organizing_meetup` | **25 / 35** | organizing an event — **two live rungs and the split is UNEXPLAINED** (W40: n=9 at 25, n=10 at 35, but September-recognized cards ran 8 at 25 to 1 at 35, so 25 is now the working default; W37: n=4 at 25, n=9 at 35; project tie, event scale/substance, and organize-plus-talk-bundled each have counterexamples — a 116-registrant, three-talk, five-project chapter event scored 25 for each of two co-hosts). **Predict 25**; treat 35 as upside. Co-organizers of one event are each credited |
| `workshop` | 35 | a hands-on, multi-part guided session |
| `course` | 50 | a full multi-lesson course |
| `project_contribution` | 5 / 10 / 15 / 20 / 25 / 40 / 50 | code/artifact contribution — **scope ladder below** (50 observed W44) |

> ⚠️ **Calibration hygiene (W31).** Scorecards are **retroactively re-based**: W30 recorded
> `meetup_talk = 20` as CONFIRMED at n=2/high-confidence, and those same two scorecards now
> read **25**. A "confirmed" rung is therefore *not* permanent — never trust a prior ledger
> diff; re-tabulate the whole corpus. Related: when a scorecard's `review.rationale` prose
> disagrees with its `scoring.base_points` field (observed on the one adjusted record),
> **trust the field** — the prose goes stale across a re-base.

> **W40 update: every type in the table is now observed.** `community_help` scored for the
> first time (n=1 at 10, of 559 cards). The history below records the pre-W40 state.
>
> Firmness note: every type in the table above is now grounded in observed scorecards
> **except `community_help`** — `workshop` (35) and `livestream` (25) were both confirmed on
> first observation in W32, at exactly their program-table values. `community_help` 5–15 has
> **never been observed scored in 241 scorecards**; treat its rung as provisional and confirm
> on first use. The `project_contribution` ladder was refined to 5 / 10 / 15 / 25 in the W28
> scan (adding the `10` bug-report rung), to 5 / 10 / 15 / 20 / 25 in W30 (the `20`
> fix/cleanup rung), and **again in W31 to 5 / 10 / 15 / 20 / 25 / 40** (the `40` rung now has
> 3 observations, W32 — it is reachable, not a fluke). **W31 re-based `organizing_meetup`
> 25 → 35 and `meetup_talk` 20 → 25**, and observed **`podcast_guest` = 20** on first sighting
> (note the slug is `podcast_guest`, *not* `podcast` — an earlier version of this table had it
> wrong). W32 re-tabulated the full corpus and **every rung above held** — no re-base.
> **W33 re-tabulated all 301 and every rung held again** — `workshop` solidified (n=1 → 3),
> the `project_contribution` 40-rung reached n=4, and its 20/25 rungs are the twin modes of
> the whole program (33 and 32 observations). `community_help` is still **never observed**
> (0 of 301). One new provisional cell: a single `meetup_talk` at **20** (see the table row).

> ✅ **Co-presenter full credit (W33, n=2 pairs).** Two ambassadors who co-present the
> **same session** (same public session URL) each score the **full rung** — observed twice
> in one week at `conference_talk` 30 apiece, no split, both high-confidence. A co-presented
> talk is a legitimate full-value contribution for each presenter. Related but distinct: the
> same talk delivered at **different venues** (different session pages) also scores as
> separate submissions per venue.

### The project tie decides the rung — on *any* type (W31 blog / W32 generalized)

A blog post is not automatically 15, and **this is not a blog-post rule.** The tie to a
*specific, named* AAIF project is load-bearing across types:

| Project tie | Outcome |
|---|---|
| Names a specific AAIF project **and** carries concrete technical detail (protocol specifics, code, implementation guidance) | **full rung** (e.g. `blog_post` 15) |
| Mentions AAIF / the program generally, but no specific project — scorecard resolves `projects: ["other"]` | **docked rung** (e.g. `blog_post` 5). ⚠️ `organizing_meetup` 25 vs 35 is **not** this dock (W36/W37: the split is unexplained — see the type table). **Exception since the W42 audit: the `General AAIF community` route** (an AAIF chapter event, its recap, or a piece about AAIF itself) also resolves to `other` but scores the **full rung** (W43: 10 October cards — `organizing_meetup` 25, `meetup_talk` 20, `blog_post` 15, `short_technical_video` 15, `social_thread` 5). W43: no `other`-only card on main carries a docked base any more, so treat the dock as unconfirmed, and treat a piece that is neither project-tied nor an AAIF community contribution as a rejection risk |
| Names a **hosted AAIF project that has no template checkbox** (any new Sandbox project) — tick *Other AAIF Project* and name it in Notes | **full rung** (W37: a Korean Agent Router guide tagged `mcp+other` scored `blog_post` **15**, rationale *"the AAIF-hosted Agent Router project"*). `other` is a dock only when there is no specific project. **Agent Router has its own checkbox since 2026-09-26** (W39: tag `agent-router`; the four earlier `other` cards were retagged at unchanged points). **Agent Skills, Open Responses, OpenEnv and OpenSandbox** (joined 2026-10-22) have their own checkboxes, and the scorecard IDs are `agent-skills`, `open-responses`, `openenv` and `opensandbox` (W43: the first five cards credit them at the full rung, `blog_post` 15, `tutorial` 20) |
| No AAIF project reference at all | **rejected** — see rejection risks |

W32 confirmed the generalization empirically: an `organizing_meetup` scored **25 instead of
35** because its event page *"does not substantiate MCP as a material focus, so the
contribution is classified under other AAIF work."* Same shape as the blog 15-vs-5 tier.

Practical: never ship anything that gestures at "agentic AI" in general — including an
**event listing or a talk abstract**. Name the project *in the artifact itself* (the reviewer
reads the public page, not your Notes), and make the technical substance concrete enough that
a developer could act on it.

### `project_contribution` scope ladder

The only variable type. Points track **how substantial + how "upstream"** the work is:

- **5** — a trivial upstream fix (one-line CLI/help/docs/link fix that merged).
- **10** — a substantive **bug report / small fix**, a rung above a trivial one-liner.
- **15** — a self-authored, AAIF-relevant **example/demo repo** that is *not* a merged
  upstream PR.
- **20** — a **merged upstream PR with clear developer/user impact**, but scoped as a
  *fix or cleanup* rather than a new capability (e.g. fixing a crash, removing stale
  naming across code/tests/logs). Added in the W30 radar scan.
- **25** — a substantial self-authored **artifact**: a whole tool/repo/library, or a merged
  PR that adds a meaningful **feature** with tests + docs.
- **40** — a **cross-cutting merged feature**: one PR spanning backend APIs, storage
  semantics, generated SDK code, UI, localization, *and* tests, where maintainer review
  confirms the feature was wanted. Added in the W31 radar scan (n=1). The distance from
  `25` to `40` is **breadth across the stack**, not just "feature + tests + docs".
  **W38 (n=8):** the reviewer's own band language is *"the top of the 15–25 point examples
  and tooling range"* vs *"a 40–50 point major-feature award"*, and the stated gate for the
  upper band is **upstream maintainer confirmation** (a maintainer-reviewed merge or
  documented maintainer collaboration in the PR thread). An **own-repo** change can also reach
  40 when it is architecture-scale and merged via PR with every layer visible (guardrails,
  deployment assets, tests, CI, docs, AGENTS.md, gateway config) — the reviewer reads
  *structure*, never runs code.
  **W52 (3 more own-repo 40s):** a pack of four complete Agent Skills (scripts, references,
  samples, tests), a policy-controlled sandbox runner with MCP and goose integration, and one
  broad merged own-repo PR. The working line: **several complete, separately usable parts** is
  40; one self-authored tool is still 25.
- **50** — **observed (W44, n=7 of 196 `project_contribution` cards).** Two shapes: a
  maintainer's **release-scale** body of upstream work, one card per tagged release (the
  release notes attribute most of its merged PRs to the submitter, and the card cites the
  release URL plus specific merged PRs; n=6), and one staff-confirmed *"course-equivalent"*
  award for certification-exam development (n=1). The gate is the same as 40: upstream
  maintainer confirmation, but at **release scope** rather than one cross-cutting PR. Do not
  predict 50 for a single PR, however broad; predict 40 and treat 50 as upside only when
  you authored most of a tagged release. **A release that bundles several distinct fixes
  is scored per fix instead (W47-W48, n=3):** staff hold it for human review (4-5 days),
  then credit each distinct unit. W47 gave four separate 20-point cards (80 in total); W48
  gave two releases ONE card each, with the total the sum of the units (235 for 13 units,
  300 for 15 fixes). The unit rungs seen: 5 (a display tweak), 10 (a maintenance
  procedure), 15 (a fixture or CI fix), 20 (a fix), 25 (a feature; a two-PR feature counts
  once). Backports, version bumps and a fix shared across two release lines earn nothing
  extra. **W52 (n=10 bundles, 225 to 960):** one card with the sum is now the settled shape;
  a cross-surface feature inside a bundle can count 40, a group of advisories closed by one
  fix counts once, and a revert of earlier credited work earns nothing. A third shape of 50
  (n=1): a curriculum-scale refresh of a public course repo, many merged PRs grouped as one
  card. For a multi-fix release, predict "per-fix, held for staff", about 20 per fix;
  never predict a total, and never predict one 50.
- **Article + apparatus are credited SEPARATELY (W38, n=3).** A measured article scores
  `blog_post` 15 and the **pinned public harness behind it** (harness code + raw results +
  reproduction docs, authored by you, submitted as its **own** issue) scores a separate
  `project_contribution` 25 — *"credits the reusable technical apparatus rather than the
  article."* A measured study is therefore a 15 + 25 = **40-point shape** when the apparatus
  is published as its own artifact.

  **The limit (W52):** a walkthrough and the sample it walks through are ONE award when they
  show the same example (the tutorial was rejected and credited inside the sample's card). The
  apparatus earns its own card only when a developer can use it without the article.

So a merged non-trivial upstream PR beats a demo repo; a demo repo beats a docs typo.
If the goal is points, **merge it upstream** and make the merge visible — and if the
change is a fix, the gap between the `20` and `25` rungs is *feature + tests + docs*.
As of W31 the **`20` rung is the mode** (21 of 44 observed) — a merged `fix(...)` with clear
user impact is the most-travelled path in the program.

## The conformance checklist (bank `confidence: high`, `human_review: false`)

The reviewer independently finds and verifies these on the **public artifact itself**.
Every one must be **unmissable without your help**:

1. **Title** — clear, on the artifact.
2. **Visible publish date** — a date the agent can read on the page. Missing/ambiguous
   date is the most common verifiability miss.
3. **AAIF-project relevance** — the artifact is *specifically* about MCP / goose /
   AGENTS.md / agentgateway. A weak or generic tie gets the score **docked** (project
   relevance is a floor, not a bonus). Anchor to **one** specific project; don't lean on
   "Other."
4. **Authorship = you** — the byline / handle / repo owner on the artifact matches your
   GitHub handle **`azigler`**. Mismatch forces the agent into an identity-linking
   judgment call (→ `medium` confidence, or a request for more info).
5. **Developer value** — it teaches or gives a developer something concrete to do. Not
   "agents are the future"; a specific, useful thing.
6. **Timing eligibility** — artifact publish date is **after 2026-06-23** (your start).
   Pre-start content is ineligible, *regardless of which leaderboard month it would land
   in* — W31 saw a strong conference talk (recording + deck + event page, a 30-point
   artifact) rejected for being delivered 6 days before the ambassador's start date.
7. **Recognition month** — ⚠️ **`recognition_month` follows the month the review is
   APPROVED, not the artifact's month** (corrected in the W31 scan; this doc previously
   said the opposite). Measured across 198 scorecards: 6 June artifacts approved in July
   were recognized **July**, and 2 July artifacts approved on Aug 1 were recognized
   **August**. So submitting in the last days of a month doesn't merely risk a late
   recalculation — it **moves the points onto the next month's leaderboard**. Observed
   intake→approval latency is same-day to ~2 days, so **submit with a ≥3-day buffer before
   month end** to secure that month's credit.

If any item is weak, the skill's output says **what to fix on the artifact before
publishing** — that's the whole point of running this *before* you ship.

## Confidence calibration

`high` = clean automated approval. `medium` doesn't cost points on its own, but it
means the agent had to make a judgment call — avoid giving it one:

- Make **authorship** obvious (same handle/byline as `azigler`; link the repo you own).
- Anchor to **one clear project**, not a scattershot of tags.
- For `project_contribution`, make the **merge status** obvious (link the merged PR),
  so it isn't guessing example-vs-upstream. **An unmerged PR is rejected, not docked**
  (W35, observed): *"project contribution submissions need to be merged before they can
  receive points"* — resubmittable once the maintainers merge it.
- Say the **type and project explicitly in Notes**.
- For **video / livestream** types, a YouTube link alone is not verifiable (W37): the
  reviewer asked for *"a dated public page or transcript that shows the title, publication
  date, creator"* and whether you are the presenter, then rejected when the content did not
  hold up. Ship with a **transcript** and a dated page, and be named in the intro/description.

## Rejection-risk check (what gets turned away)

These patterns get **rejected with no scorecard**. Flag any that apply:

- **Selection / announcement / self-promotion** — "I became an ambassador" posts, or
  posts about the program itself rather than a technical contribution.
- **Amplification without substance** (new, W32) — a social post that *promotes* an event,
  release, or announcement but carries **"no technical explanation, practical guidance, or
  another developer-useful resource"** is rejected outright. Observed on a post promoting the
  MCP 7-28 release parties: *"Social submissions need more than event promotion or general
  amplification to qualify."* ⚠️ **This is the trap for the `/amplify` step**: the
  announcement thread for your own shipped piece is **not** automatically a 5-pt
  `social_thread`. The 5 points are for **developer value**, not for posting — the thread has
  to teach something that stands on its own.
- **No specific AAIF-project tie** — generic agent-philosophy or thought-leadership with
  only a loose connection; anything that would land as `project:other`. W31 confirmed the
  exact bar: a well-written piece was rejected for not referencing MCP or any AAIF project
  **by name** and for lacking *"concrete technical detail (protocol specifics, code,
  implementation guidance)."* Note the near-miss below this line is scored, not rejected —
  a general-AAIF-but-no-project post lands `blog_post` **5** instead of 15.
- **Increment to an already-scored parent** (new, W31) — a piece that reads as *part of* a
  contribution that already received points earns **nothing**. Observed: a new lesson added
  to a course that had already been awarded the full 50 was turned away as *"part of that
  same course rather than a separate contribution."* ⚠️ **This is the trap for multi-piece
  arcs** (whitepaper + companion blog, series parts, a talk plus its writeup): each piece
  must carry its **own thesis and its own defensible contribution**, not be an excerpt,
  recap, or "accessible lead" of an already-submitted artifact. If two pieces share a
  spine, differentiate them explicitly in the Notes — or submit only one. **The boundary
  (W37, n=2):** two *standalone* treatments of one topic in different formats by the same
  author are **both** credited (a repo pc 25 + its writeup 15; a video 15 + a blog 15 on the
  same draft extension, same week). The trap is the excerpt/recap, not the topic.
- **Duplicate artifact or contribution AREA** (new, W35 — three grades observed in one
  window): (a) resubmitting the **same artifact** under a new issue → 0 (the reviewer
  hash-stamps reviewed content and cross-references prior issues); (b) a **different facet
  of an already-credited artifact** (e.g. the site for a tool whose repo+CLI already
  scored) → 0 — secondary project references "do not establish a separate contribution";
  (c) sharpest: a **genuinely new artifact in the same contribution area** as your own
  earlier-credited work → 0 (*"implements the same underlying contribution already
  credited"*). ⚠️ **Each submission must claim a NEW contribution area** — a second tool,
  writeup, or facet in an area you've already been credited for earns nothing.
- **Translation or cross-post of an already-submitted article → 0** (new, W36): *"Cross-posts
  or translations of the same article count once"* — a second-language version of a credited
  post scored nothing. Syndication (own site + aaif.io + LinkedIn Pulse) is ONE submission;
  submit the canonical URL once. (W52: staff credited one localized reference sheet at 10 as
  its own decision; keep predicting 0.) **W41: splitting does not multiply credit.** An aaif.io
  republication of an already-credited article, split into two parts, scored 0 for each part;
  the reviewer counted the earlier complete article as the single credit.
- **Project mentioned only in passing → 0, in every type** (confirmed W36 across slides, a
  social reel, and a conference talk; W37 added a livestream — three ambassadors promoting
  the program did not substitute for a project focus): a talk where the project *"appears briefly… as an
  implementation that was replaced"* is 0, not 30; a reel that *lists* projects among skills
  is 0. The project must be a **meaningful focus** that helps a developer understand or use it.
- **Canonical-project identity; approval is not final** (new, W42): a staff eligibility
  audit (2026-10-11) **removed nine already-approved scorecards**
  (180 points). The issue labels stayed `approved`; only the scorecard JSON was deleted. The
  reasons: **WebMCP credited as MCP** (6; WebMCP is not the MCP project); **MCP event
  branding** did not establish substantive MCP coverage in the article; **generic agent
  communication** did not establish coverage of the **specific A2A protocol**; a **personal
  ambassador-appointment announcement** does not qualify under the community policy. Ticking a
  project means covering THAT canonical project, not a namesake, a neighbour or an event name.
  W52 rejected two more WebMCP talks: an award removed in the audit does not carry over.
  W48 repeated it on new cards: an article on a cloud vendor's similarly named agent sandbox
  was rejected as not OpenSandbox, and talks whose slides mention MCP only in passing were
  rejected as not substantive coverage. The slides or the text are the evidence.
  Since the audit, every new rationale opens with an **eligibility route** —
  `canonical AAIF project contribution`, or `General AAIF community` (AAIF chapter events and
  recaps, schema project `other`, no project credit claimed) — and then cites the **exact
  section or paragraph** that proves each ticked project. Mirror that in Notes: one line per
  ticked project, naming the section of the artifact that proves it.
- **Unverifiable scope or date → `needs-human-review`** (new, W35 — first occurrence): a
  deployed artifact whose **source repo is private** and whose only visible date is a
  "last updated" footer doesn't get rejected — it stalls in a new `needs-human-review`
  state (no scorecard, staff judgment) because the reviewer can't verify completed scope
  or post-start timing. Prevention: keep the source public and carry a verifiable launch
  date. Not a rejection, but treat it as one when predicting: points are indefinitely
  deferred. **W36 added a second, process-side trigger:** a scorecard PR closed without being
  merged parks the issue in `needs-human-review` for staff — nothing the submitter can
  prevent, but it means a "scored" submission is not credited until the scorecard is on main.
- **Same contribution area as your OWN earlier credit → 0** (W35 rule, n=2 as of W36 — a
  reimplementation of an already-credited tool in a new repo scored 0). ⚠️ This bears on
  **our** portfolio: any follow-on to a credited piece must claim a **different area** and
  say so in the Notes (e.g. audit/forensics vs an already-credited cost-attribution piece).
  **The complement (W37):** a *substantial expansion* of your own credited artifact — new
  measurements on a newer version, revised conclusions, a new surface with its own findings
  and tooling — scored a **new** `project_contribution` 25. New findings are a new
  contribution; the same findings in a new wrapper are not. Enumerate what is new in Notes.
- **Pre-start artifact** — delivered/published before your start date (2026-06-23). Applies
  even to high-value, fully-verifiable work, and *regardless of leaderboard month*.
  **Sharpened W33:** *updating* a pre-start artifact does **not** re-qualify it — a course
  published pre-start was rejected with *"later presentation updates do not establish a new
  post-start course contribution."* The reviewer checks the **repo history** for the true
  publication date (and, notably, also verified the license and counted the lessons). The
  eligible move is a genuinely **new** post-start artifact, not a refresh of an old one.
- **Talk with only an event page → `needs-info`** (W52, n=4 in one week) — the program proves
  the session happened, not what it taught. Attach slides, a recording or session notes that
  show the project material. A repeat of the same talk at a new venue is a staff decision.
- **README and code disagree → `needs-info`** (W52) — the reviewer compares README claims with
  the source and asks for a merged correction before it scores.
- **Evidence inconsistency** (W33) — the reviewer genuinely reads the whole artifact (all
  slides of a 28-slide deck) and cross-checks it against the submission: a deck labeled for
  a *different event* than the submitted session was called out in a rejection. Make sure
  the artifact, the URL, and the Notes all describe the same thing.
- **Meta / self-referential** — tooling *about* the ambassador program rather than a
  contribution *to* an AAIF project.
- **Working-group participation → rejected, out of scope** (new, W40, staff-reviewed): a
  working-group survey was closed with no points: *"Working group participation is valuable,
  but it is a separate program and does not automatically qualify for Ambassador credit."*
  WG work earns credit only when it yields a separate developer-facing artifact (a post,
  tutorial, talk or tool) with a direct tie to a named AAIF project. ⚠️ This bears on our
  `wg:` beads: joining or serving a WG is not itself a submission.
- **Not a scoreable type** — a format the reviewer can't map to the point table.

**Rejection is not terminal.** The rework-and-resubmit path works: tie it harder to one
specific AAIF project, reframe it to a scoreable (ideally higher) type, and resubmit as
a **fresh** issue. This skill turns a would-be rejection into a shaped resubmission.

## The Notes field — your brief to the reviewer

The Notes field is the one place you directly steer classification. *"Help the agent
help you."* Always state, concisely:

- The **type** you're claiming (and why it qualifies — e.g. "step-by-step, reproducible
  → tutorial").
- The **AAIF project(s)**, anchored to the most specific one.
- The **publish date**.
- Your **role / handle** on the artifact (authorship link).
- The **developer value** in one line.
- Any **evidence** the agent should check (merged-PR link, session page, repo).
- If the project has **no checkbox yet** (any new Sandbox project; Agent Router got its own
  box 2026-09-26), tick **Other AAIF Project** and **name the project here** — it scores at the
  full rung when named (W37).

## Draft the [Submission] issue body

Fill this exact template (`.github/ISSUE_TEMPLATE/ambassador-submission.md`), title
`[Submission]: <artifact title>`:

```markdown
## Ambassador

@azigler

## Contribution URL

<canonical public URL>

## AAIF Project

Check all that apply:

- [ ] goose
- [ ] MCP
- [ ] AGENTS.md
- [ ] agentgateway
- [ ] A2A
- [ ] Agent Router
- [ ] Agent Skills
- [ ] Open Responses
- [ ] OpenEnv
- [ ] OpenSandbox
- [ ] Other AAIF Project

## Notes

<the Notes brief above: claimed type + why · project anchor · publish date ·
authorship/handle · developer value · evidence links>

## Social Links for AAIF Amplification

<social post URL(s) to boost — include to set promotable:true>
```

Check the box(es) for the anchored project. Prefer **one canonical URL**.

## ⛔ Submit gate — never post without Zig

**NEVER open the submission issue, comment, or any AAIF-facing action.** This skill
produces the drafted issue body and the conformance verdict and **STOPS**. Zig reviews
and sends it himself, every time (hard rule — see CLAUDE.md). Never assume prior
approval carries to the next submission.

### Mechanics for when the go-ahead IS given (verified 2026-08-01 on #404)

- **`gh issue create --body-file` works.** The web form is NOT required. The repo's
  `.github/workflows/label-submission-issues.yml` fires on `issues: opened` for any title
  starting with `[Submission]:` and applies `status:needs-agent-review` itself.
- ⚠️ **The label lands ~2s AFTER creation.** Checking immediately returns `labels: []`,
  which looks exactly like a submission that failed to enter the queue. It is a race, not
  a defect — re-check after a beat before concluding anything. (The template also declares
  the label in its front-matter, but template labels only apply via the web form, which is
  what makes the empty first read so convincing.)
- **Ambassadors cannot self-label**: `POST /issues/{n}/labels` → `403 Must have admin
  rights`. So if the workflow ever genuinely doesn't fire, the fix is to re-create the
  issue with a conforming title, not to try to patch the label on.
- **Canonical URL hygiene** — strip tracking params before they land in a public issue.
  LinkedIn's mobile "copy link to post" yields an `lnkd.in/p/...` shortlink that 301s to a
  `...-share-...` URL carrying `utm_*` **and an account-scoped `rcm=` token**. Resolve it
  and submit the page's own `og:url` instead. Note LinkedIn handle (`andrewzigler`) ≠
  GitHub handle (`azigler`); state the mapping in Notes so authorship needs no inference.

## The conformance report (this skill's output)

Produce a scannable verdict:

```
AAIF conformance — <artifact title>
─────────────────────────────────────
Detected type   : tutorial            → 20 pts (predicted total 20; no bonuses exist)
Higher type?    : none legitimate — it's a genuine step-by-step (not workshop: single-part)
Project anchor  : MCP                  ✓ specific
Verifiability   : title ✓ · publish-date ✓ · authorship(@azigler) ✓ · dev-value ✓ · timing ✓ (2026-07)
Confidence est. : high (no judgment calls left for the agent)
Rejection risk  : none flagged
Recognition mo. : 2026-07 (publish + submit this month)
────────────────────────────────────
Fix before publish: <list, or "none">
Issue body        : <drafted above>
Verdict           : READY TO SUBMIT — awaiting Zig's go-ahead (submit gate)
```

If anything is weak, the verdict is **SHAPE FIRST** with the concrete fixes, not
READY.

## The LinearB / Dev Interrupted candidate-staging lane

Work Zig does for LinearB / Dev Interrupted can become an AAIF submission **when it
legitimately ties to an AAIF project** and can stand vendor-neutral. The lane:

1. **Vendor-neutral gate** — does the artifact teach something about MCP / goose /
   AGENTS.md / agentgateway on its own merits, with the LinearB/DI tie as *at most one
   closing link*? If it's really a product piece, it fails the gate — don't stage it.
2. **Classify + predict** — run the type/points model above on it as-is.
3. **Shape for verifiability** — often the LinearB/DI publish already has a clean date +
   byline; confirm authorship reads as `azigler` (or is clearly co-authored by you) and
   the AAIF-project anchor is explicit in the piece, not just implied.
4. **Draft + gate** — draft the issue body, produce the conformance report, **stop for
   Zig**. (Automation wiring — pulling candidates automatically — is a later bead; this
   lane is manual by design for now.)

Reason it's manual: the vendor-neutral + authorship judgment is exactly the kind of call
that should stay human, and every AAIF-facing action is gated on Zig regardless.

## Anti-patterns

- **Mislabeling to grab a higher type.** The agent verifies; a blog dressed as a
  "tutorial" without real reproducible steps reads as blog (or worse, flags for review).
  Claim the highest *legitimate* type, no higher.
- **Underselling.** A genuine step-by-step submitted as `blog_post` leaves 5 points on
  the table. Classify honestly *upward* too.
- **Leaning on `project:other` / scattershot tags.** Weak project ties get docked; breadth
  doesn't add points. Anchor to one.
- **Submitting late in the month.** Recognition month = the month the review is
  **approved** (W36: measured n=421/422), so a submission approved on the 1st is next
  month's point. Submit with a ≥3-day buffer before month end.
- **Publishing before running this.** The value is shaping the artifact *before* it's
  public, while the date/byline/anchor are still editable.
- **Ever posting to AAIF without Zig.** The submit gate is absolute.
