#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C.UTF-8
# A hook's Git settings must not follow a test into its scratch repo.
local_vars=$(git rev-parse --local-env-vars)
git_rc=$?
for name in $local_vars; do unset "$name"; done

start=$SECONDS
files=0 ran=0 slow=0 failed=0
finish() {
  echo "AAIF_TESTS_RESULT=$1 files=$files ran=$ran slow-not-run=$slow failed=$failed wall_s=$((SECONDS-start))"
  exit "$2"
}
unknown() { echo "$*" >&2; finish could-not-evaluate 2; }
(( git_rc == 0 )) || unknown "cannot read Git environment"
all=0
if [[ ${1:-} == --all ]]; then all=1; shift; fi
(( $# == 0 )) || unknown "usage: bash bin/test-all.sh [--all]"
cd "$(dirname "$0")/.." || unknown "cannot reach repo"
command -v timeout >/dev/null || unknown "missing timeout"
out=$(mktemp -d) || unknown "cannot create test logs"
trap 'rm -rf -- "$out"' EXIT
git ls-files -z --cached --others --exclude-standard >"$out/files" || unknown "cannot list tests"

tests=()
while IFS= read -r -d '' f; do
  [[ -f $f ]] || continue
  case "$f" in
    submissions/*|bin/test-all.sh) continue ;;
  esac
  if [[ $f =~ ^(bin/test-[^/]*\.sh|tests/[^/]+/run\.sh|bin/tutorial-rig/test\.sh)$ ]]; then
    ((files+=1))
    if (( ! all )); then
      if grep -Eq '^# test-all: slow \(.+\)$' "$f"; then
        echo "slow, not run: $f"
        ((slow+=1))
        continue
      elif (( $? != 1 )); then
        unknown "cannot read $f"
      fi
    fi
    tests+=("$f")
  elif [[ $f =~ (^|/)(tests?/.*\.(sh|py|[cm]?[jt]s)|[^/]*selftest[^/]*|verify[^/]*\.(sh|py|[cm]?[jt]s)|(tests?|check|spec)[._-].*|.*[._-](tests?|spec)\..*)$ ]]; then
    echo "WARNING: unrecognized test, not run: $f"
  fi
done <"$out/files"
(( files )) || unknown "no tests found"

# Keep at most three jobs in flight. Each has its own log.
pids=()
collect() {
  local i=$1 rc
  wait "${pids[i]}" && return
  rc=$?
  ((failed+=1))
  if (( rc == 124 )); then echo "TIMED OUT ${tests[i]}"; else echo "FAILED ${tests[i]} rc=$rc"; fi
  tail -20 "$out/$i"
}
for i in "${!tests[@]}"; do
  if (( i >= 3 )); then collect "$((i-3))"; fi
  echo "run: ${tests[i]}"
  limit=300
  if grep -Eq '^# test-all: slow \(.+\)$' "${tests[i]}"; then limit=900; fi
  timeout -k 10s "${AAIF_TEST_LIMIT:-$limit}" bash "${tests[i]}" </dev/null >"$out/$i" 2>&1 &
  pids+=("$!")
  ((ran+=1))
done
for ((i=ran>3 ? ran-3 : 0; i<ran; i++)); do collect "$i"; done
(( failed == 0 )) || finish failed 1
finish ok 0
