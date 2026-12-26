#!/usr/bin/env bash
# Refresh the shared hooks without replacing a different hook.
set -eu
src="$(cd "$(dirname "$0")" && pwd)/hooks"
hooks_dir=$(git rev-parse --git-path hooks)
mkdir -p "$hooks_dir"
for hook in pre-commit pre-push; do
  dest=$hooks_dir/$hook
  marker=aaif-handoff-scrub-gate
  if [[ $hook == pre-push ]]; then marker=aaif-test-all-warning; fi
  if [[ -L $dest || ( -e $dest && ! -f $dest ) ]] ||
     { [[ -e $dest ]] && ! grep -q "^# $marker\( \|$\)" "$dest"; }; then
    echo "install-hooks: $dest is not our hook. Merge $src/$hook by hand." >&2
    exit 1
  fi
done
for hook in pre-commit pre-push; do
  install -m 755 "$src/$hook" "$hooks_dir/$hook"
  echo "install-hooks: installed $hooks_dir/$hook"
done
