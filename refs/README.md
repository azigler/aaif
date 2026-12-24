# refs — the AAIF ambassador research archive

Active reference material the harness loads to do the work. The deliverable of
"comprehension first": grounded, greppable, and cited.

## Index

| File | What it is |
|---|---|
| [`aaif-overview.md`](aaif-overview.md) | What AAIF is — mission, the four projects, members, the GitHub org (working groups, public-agents, landscape), channels. |
| [`gateway-request-log-cookbook.md`](gateway-request-log-cookbook.md) | The verified DuckDB-over-SQLite query cookbook (schema, gotchas, tested queries) the `/agentgateway` skill's four components share. |
| [`research-paper-pipeline.md`](research-paper-pipeline.md) | The venue-neutral research-paper / whitepaper cookbook — read it when `/submission` Step 3 picks a paper. |
| [`pulse-ledger.jsonl`](pulse-ledger.jsonl) | Append-only JSONL record of autonomous loop ticks (e.g. `aaif-radar`) and their outcomes/proof — so nothing runs unaccounted for. |
| `session-handoff--<window>.md` | The rotating handoff notes written by `/offboard`, one per tmux window (`refs/.handoff-per-window` opts in): [`session-handoff--aaif.md`](session-handoff--aaif.md) for the main seat, `session-handoff--aaif-weekly.md` for the weekly window. Each holds the state at the end of that window's last session (open beads, what to do first next). |
| [`draft-review-surface.md`](draft-review-surface.md) | Zig's standing weekly draft-review process (ruled 2026-08-28): every draft ships as a built page on the compendium, off the website, never to the terminal. |
| [`interview-first-drafting.md`](interview-first-drafting.md) | The interview-first drafting process for long-form pieces under Zig's name (ratified 2026-08-28): quarry the draft from his own words, then edit. |
| **`program/`** | The Ambassador Program itself. |
| [`program/ambassador-program.md`](program/ambassador-program.md) | **Authoritative mechanics** — commitment, contribution types, the submission workflow, the points table, scorecards, perks, renewal. Distilled from the handbook. |
| [`program/strategy-top-ambassador.md`](program/strategy-top-ambassador.md) | The playbook — what "top ambassador" means, Andrew's leverage, the cadence engine, selection heuristics, opening moves. |
| [`program/brand-and-social.md`](program/brand-and-social.md) | Badge kit, bio language, tagging/handles, year-round post formats. |
| [`program/voice-and-posting-examples.md`](program/voice-and-posting-examples.md) | Canonical exemplars of how Zig posts about AAIF — the register to match; pairs with `brand-and-social.md` and the global `/zig-voice`. |
| [`program/ship-gates.md`](program/ship-gates.md) | The ship gates — the hard verification checks a contribution clears before it ships (anti-slop, never-touch-AAIF-without-Zig, no-peer-gossip). |
| [`program/aaif-blog-guidelines.md`](program/aaif-blog-guidelines.md) | AAIF's own editorial + intake guidelines for the aaif.io blog (authored by AAIF). |
| **`projects/`** | Per-project contribution-surface briefs (where to contribute, current state, 6 tailored ideas each). |
| [`projects/agents-md-and-public-agents.md`](projects/agents-md-and-public-agents.md) | AGENTS.md + public-agents — **Andrew's strongest lane.** |
| [`projects/goose.md`](projects/goose.md) | goose — local-first agent framework. |
| [`projects/agentgateway-and-working-groups.md`](projects/agentgateway-and-working-groups.md) | agentgateway + the 7 working groups + landscape. |
| [`projects/mcp.md`](projects/mcp.md) | MCP — the protocol. |
| [`projects/a2a.md`](projects/a2a.md) | A2A — agent-to-agent interoperability (joined AAIF 2026-08-17). |
| [`projects/agent-router.md`](projects/agent-router.md) | Agent Router — the renamed Envoy AI Gateway, AAIF's second gateway (joined 2026-09-09). |
| [`projects/opensandbox.md`](projects/opensandbox.md) | OpenSandbox — open agent isolation platform from Alibaba (joined 2026-10-22). |
| **`brand/`** | Logos, the Credly badge, the announcement header. |
| [`brand/aaif-brand-guidelines.md`](brand/aaif-brand-guidelines.md) | AAIF's own brand system for any branded visual (authored by AAIF); logos and fonts in `brand/assets/`. |

## Provenance

The program docs (`program/`) are distilled from the official AAIF Ambassador
Handbook + social sharing guide + aaif.io. **The source PDFs are held privately
(in the gitignored `.local/`), not republished here** — we share our distilled
notes, not AAIF's documents verbatim.

> 📎 **`.local/` is the private half of this archive.** It's gitignored (never
> committed/published) but it's still **reference material — read it like `refs/`**:
> the authoritative source PDFs live in `.local/program-pdfs/`, and the Asana
> planning-hub IDs + private notes in `.local/private-notes.md`. Consult it for
> grounding; never copy its contents into tracked files. (Harness rule in
> `../CLAUDE.md`.)

The project briefs (`projects/`) were researched 2026-06-24 against the live
repos via web fetch + the GitHub API; each carries its own sources + accuracy
flags. **Re-verify before publishing** — these projects move fast.
