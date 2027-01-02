#!/usr/bin/env bash
# Point git at the tracked hooks in bin/hooks, so each clone and builder runs them.
# Refuses when that would switch off a hook or a hooks folder that is not ours.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/hooks"
old_dir=$(git rev-parse --git-common-dir)/hooks
current=$(git config core.hooksPath || true)
if [[ -n $current && $current != bin/hooks ]]; then
  echo "install-hooks: core.hooksPath is $current, not ours. Merge $src by hand." >&2
  exit 1
fi
for hook in pre-commit pre-push; do
  [[ -x $src/$hook ]] || { echo "install-hooks: $src/$hook is missing or cannot run." >&2; exit 1; }
  dest=$old_dir/$hook
  marker=aaif-handoff-scrub-gate
  if [[ $hook == pre-push ]]; then marker=aaif-test-all-warning; fi
  if [[ -L $dest || ( -e $dest && ! -f $dest ) ]] ||
     { [[ -e $dest ]] && ! grep -q "^# $marker\( \|$\)" "$dest"; }; then
    echo "install-hooks: $dest is not our hook. Merge $src/$hook by hand." >&2
    exit 1
  fi
done
git config core.hooksPath bin/hooks
rm -f "$old_dir/pre-commit" "$old_dir/pre-push" # our copies from before
echo "install-hooks: core.hooksPath is bin/hooks"
