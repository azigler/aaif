---
name: housekeeping
description: Check the aaif references and skill directories against refs/README.md, CLAUDE.md and README.md. Run during housekeeping or before a release.
---

# housekeeping (aaif-local)

## Index-vs-disk drift lint

Check all three hand-maintained indexes when files or skills change:

- `refs/README.md` — the index of the `refs/` archive
- `CLAUDE.md` — the `.claude/skills/` list (routing table + file-layout tree)
- `README.md` — the public-facing skills table

On 2026-08-01 three skills were missing from the public README while
the other indexes passed. Add any future index to the same check.
One index entry covers all per-seat handoffs (aaif-1i4t).

Run this from anywhere in the repo to flag drift. It exits non-zero if any file
on disk is missing from its index (the common failure).

```bash
cd "$(git rev-parse --show-toplevel)" || exit 2
python3 - <<'PYTHON'
import os, re, sys
from pathlib import Path

refs, guide, public = (Path(p).read_text() for p in
                       ('refs/README.md', 'CLAUDE.md', 'README.md'))
missing = []

def unreadable(error):
    raise error

for root, _, names in os.walk('refs', onerror=unreadable):
    for name in names:
        if name == 'README.md' or re.fullmatch('session-handoff--.*[.]md', name):
            continue
        path = Path(root, name)
        if path.suffix in ('.md', '.jsonl') and str(path.relative_to('refs')) not in refs:
            missing.append(f'{path} missing from refs/README.md')

for path in Path('.claude/skills').iterdir():
    if not path.is_dir():
        continue
    skill = path.name
    if not re.search(r'(?<![\w-])' + re.escape(skill) + r'(?![\w-])', guide):
        missing.append(f'{skill} missing from CLAUDE.md')
    if f'`{skill}`' not in public:
        missing.append(f'{skill} missing from README.md')

for item in missing:
    print('DRIFT:', item)
print('index-vs-disk:', 'DRIFT' if missing else 'clean')
sys.exit(int(bool(missing)))
PYTHON
```

When it flags drift, add the missing entry to the index (or remove the phantom
row) — never suppress the check. A forward reference (indexing a file a
same-wave worker is still adding) is fine: the lint only flags files present on
disk but absent from the index, so a not-yet-created path stays quiet until it
lands.
