---
name: camp-publish
description: Prepare a camp note and social post for andrewzigler.com. Coordinate the private preview and approved publication with az3. Use at the Publish step of /submission for articles and tutorials. AAIF submission needs separate approval.
metadata:
  author: Andrew Zigler
  organization: independent (AAIF Ambassador)
  version: "1.0"
---

# /camp-publish — publish a finished piece to andrewzigler.com

Prepare the camp note and social post together. az3 owns the site build,
preview, vault write and publication at `andrewzigler.com/feed/<slug>`.

## When to fire
- Bring the article and social post to pigeon first. Run `/scrutinize` and
  arrange the preview for Zig. His yes to this piece is required for Step 3.
- NOT the AAIF submission — that's a separate, human-gated GitHub issue (`/aaif-review`), only
  after the piece is publicly live.

## The pipeline

The daily build fetches the vault's `camp/` folder, replaces the local
`in/camp/` copy and publishes the rendered pages. The backup is a fallback.

## Step 1 — Build the publish note
Start from the reviewed working draft (`submissions/.../TUTORIAL.md`). Produce `PUBLISH.md`:

**Frontmatter — match the article lexicon EXACTLY.** The build's validator
(`vite-plugin-02-validate-frontmatter`) **STRIPS any field not in the lexicon** and injects missing
required ones, so use only these keys:
```yaml
---
title: "<title>"                 # required
published: "YYYY-MM-DD"          # required — the PT date the piece goes live
slug: "<kebab-slug>"            # required — becomes /feed/<slug>
tags:                            # required — these three, verbatim:
  - com.andrewzigler.content.article
  - www-andrewzigler-com         # site tag -> routes it to andrewzigler.com
  - camp-note
image: "https://cdn.zig.computer/.../header.png"   # optional — the hero; host via /cdn
category: "Devlog"              # optional, free string; in use: Devlog · Personal · Review · History
---
```
(Full lexicon: `~/andrewzigler3/public/shared/lexicon/v1/com.andrewzigler.content.article.json`. Other
optional fields: `url`, `last_updated`, `status`, `url_substack`, `url_linkedin`.)

**Body transform** (it's MDX):
- **Strip** the internal provenance HTML comment (MDX has no HTML comments), the **H1** (the title
  renders from frontmatter), and the **top `---` hr** after the dek.
- **Keep** the dek + prose. Start the body with prose/dek (no H1).
- The **hero image goes in frontmatter `image:`**, NOT inline — don't duplicate it at the top of the body.
- Body figures are plain markdown `![alt](https://cdn.zig.computer/...)`. Host every image via **`/cdn`**
  (Zig won't put binaries in the site repo); external CDN URLs render fine.

## Step 2 — Validate it ACTUALLY builds (never land an unvalidated note)
A bad note **fails the whole www build and skips the deploy**, so gate on two checks:

1. **MDX compiles** (fast; catches stray `<`/`{` outside code — the common MDX footgun):
   ```bash
   cd ~/andrewzigler3 && node --input-type=module -e '
     import {compile} from "@mdx-js/mdx"; import fs from "node:fs"; import matter from "gray-matter";
     const {content}=matter(fs.readFileSync(process.argv[1],"utf8"));
     await compile(content).then(()=>console.log("MDX OK")).catch(e=>{console.error("MDX FAIL:",e.message);process.exit(1)});
   ' /path/to/PUBLISH.md
   ```
   (All `<placeholder>` / `{json}` must sit inside backticks or fenced code blocks.)
2. **Full build.** Use az3's worktree preview in Step 2.5 for the draft.
   After approval, az3 must build the final version in a worktree. Require
   exit 0 and the rendered `feed/<slug>/index.html` in the client output
   before the vault write. Never stage a draft in the main checkout.

## Step 2.5 — The preview: the real page, off the website

**Zig, 2026-12-23, verbatim:** "Don't use the "status: hidden" to publish drafts to the
website bc you can still find them publicly. The better way would be to build the page and
put it on the compendium for me to open in a tab and see with all the styling and stuff,
entirely off the website. Just use the build process then move the result to compendium".

- **No draft goes in the vault before his yes**, hidden or not.
- **He reviews the rendered page**, never raw markdown or a hand-built HTML page.
- az3 owns the command: `scripts/draft-preview.sh` in `~/andrewzigler3`. It runs the site's
  real build in a worktree and puts the one page on the compendium. How to call it:
  `~/andrewzigler3/.claude/skills/zettelkasten/SKILL.md`, section 6.5.

1. Write the draft in the Step 1 shape and run the MDX check (Step 2.1). A placeholder
   `published:` date and a working title are fine; say so in the review message.
2. Send az3 the draft, post and header. az3 runs the command and returns
   the compendium address. Show Zig the post with the rendered article.
3. Open the address before you give it to Zig: title, header, figures, and phone width
   (390px). Give him the full-design address, which ends in `?raw=1`. The phone menu button
   and MDX live components do not run in a preview: tell him if the draft has them.
4. A new draft goes to the **same** page (`--id <cp-id>`), so his address stays the same.
5. Header and data files stay local until he approves. They go to the CDN at publish.

The tailnet staging server (`aaif-stage-review`) that this step used is retired.

## Step 3 — Land it in the vault, after Zig's yes

After the approved build passes, az3 publishes the assets and uses
`zk-write.sh create` to land the approved note as `YYYYMMDD <slug>.md` in
`camp/`. Have az3 run `zk-write.sh read` and compare the frontmatter and
line count with the approved file. Land before the daily 20:00 PT build.

## Step 4 — Verify after publish
After the build runs, load `https://andrewzigler.com/feed/<slug>` (the bare host 308s to `www.`; verify
the final URL) and confirm the title, `published` date, hero image, and figures render — at phone
width (390px) as well as desktop, with `scrollWidth <= viewport` as the clipping check.

**Verify by the ABSENCE of the superseded text, not the presence of the new.** Every review round
cuts or rewords something; grep the live HTML for each cut phrase (a sentence removed, an old
number, an old H2) and require zero hits. The presence of the new text proves only that *a* build
ran; the absence of the old proves it ran on the version you landed (learned 2026-09-13 over four
same-day rounds). Re-run the pre-publish privacy battery on the live HTML too — the build can
render exports the body-only greps never reached.

Then keep any review gist in sync, and proceed to the (separate, gated) `/aaif-review`
+ AAIF submission with the now-public URL.

## Gotchas (learned building this)
- **Lexicon strips unknown frontmatter fields** — a typo'd key vanishes silently. Match the schema exactly.
- **Date is the PT date.** The build fires at 8pm PT (03:00Z in PDT, 04:00Z in PST: the timer is in local time); a piece landing the evening of the 8th
  (PT) publishes on the 8th, even though UTC has ticked to the 9th. Filename + `published` use the PT date.
- **MDX ≠ markdown.** Bare `<word>` or `{obj}` in prose is parsed as JSX and breaks the build. Keep them in code.
- az3 writes through the vault tool. Quote filenames that contain spaces.

## See also
- `/submission` — the end-to-end contribution pipeline; this is its Publish step.
- `/zig-voice` — the draft must be in his voice before it lands here.
- `/cdn` — host the hero + figures and get the embeddable URLs.
- `/aaif-review` — the SEPARATE, gated AAIF submission that follows publication.
