#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export HOME="$tmp"
git init -q "$tmp/other"
git init -q "$tmp/repo"
cd "$tmp/repo"
mkdir -p bin/{hooks,foo,tutorial-rig} tests/x submissions/tests refs
cp "$here"/{test-all,install-hooks}.sh bin/
cp "$here"/hooks/{pre-commit,pre-push} bin/hooks/
expect() {
  local rc=$1 pattern=$2 got=0
  shift 2
  output=$("$@" 2>&1) || got=$?
  if [[ $got != "$rc" || $output != *"$pattern"* ]]; then
    printf 'expected rc=%s and %s, got rc=%s\n%s\n' "$rc" "$pattern" "$got" "$output"
    exit 1
  fi
}
echo 'exit 1' > submissions/tests/test.sh
expect 2 'could-not-evaluate files=0' bash bin/test-all.sh
echo '[[ $LC_ALL == C.UTF-8 && -z ${GIT_DIR+x} ]]' >bin/test-green.sh
git add bin/test-green.sh
expect 0 'ok files=1 ran=1' env GIT_DIR="$tmp/other/.git" bash bin/test-all.sh
echo 'exit 1' >tests/x/check.sh
echo 'exit 1' >bin/foo/test.sh
touch tests/x/run.py bin/selftest.sh bin/foo/verify.py
printf '%s\n' '# test-all: slow (fixture)' 'touch ran-slow' >bin/tutorial-rig/test.sh
expect 0 'ok files=2 ran=1 slow-not-run=1 failed=0' bash bin/test-all.sh
grep -F 'WARNING: unrecognized test, not run: tests/x/check.sh' <<<"$output"
grep -F 'WARNING: unrecognized test, not run: bin/foo/test.sh' <<<"$output"
for f in tests/x/run.py bin/selftest.sh bin/foo/verify.py; do
  grep -F "WARNING: unrecognized test, not run: $f" <<<"$output"
done
grep -F 'slow, not run: bin/tutorial-rig/test.sh' <<<"$output"
[[ ! -e ran-slow ]]
expect 0 'ok files=2 ran=2 slow-not-run=0 failed=0' bash bin/test-all.sh --all
[[ -e ran-slow ]]
echo 'echo red-output; exit 1' >tests/x/run.sh
expect 1 'failed files=3 ran=2 slow-not-run=1 failed=1' bash bin/test-all.sh
grep -F red-output <<<"$output"
echo 'sleep 20' >tests/x/run.sh
expect 1 'TIMED OUT tests/x/run.sh' env AAIF_TEST_LIMIT=1 bash bin/test-all.sh
echo 'echo red-output; exit 1' >tests/x/run.sh

echo foreign >.git/hooks/pre-push
expect 1 'not our hook' bash bin/install-hooks.sh
[[ $(<.git/hooks/pre-push) == foreign ]]
[[ -z $(git config core.hooksPath) ]]
cp bin/hooks/pre-push .git/hooks/pre-push # our copy from before: the installer removes it
git config core.hooksPath elsewhere
expect 1 'not ours' bash bin/install-hooks.sh
[[ $(git config core.hooksPath) == elsewhere ]]
git config --unset core.hooksPath
bash bin/install-hooks.sh
[[ $(git config core.hooksPath) == bin/hooks && ! -e .git/hooks/pre-push ]]
bash bin/install-hooks.sh # a second run is safe
git config user.name tester
git config user.email tester@example.org
git commit -qm base
base=$(git rev-parse HEAD)
touch refs/pulse-ledger.jsonl
git add refs/pulse-ledger.jsonl
git commit -qm ledger
export AAIF_PUSH_RUNNER=env # run here: a scratch repo goes to no other machine
push_input() {
  echo "HEAD $(git rev-parse HEAD) refs/heads/main $base"
}
[[ -z $(push_input | bin/hooks/pre-push 2>&1) ]]
git add tests/x/run.sh
git commit -qm red
expect 0 'WARNING: tests did not pass' bin/hooks/pre-push < <(push_input)
grep -F 'AAIF_TESTS_RESULT=failed' <<<"$output"
echo 'exit 0' >tests/x/run.sh
git commit -qam green
expect 0 'AAIF_TESTS_RESULT=ok' bin/hooks/pre-push < <(push_input)
[[ $output != *$'\n'* ]]
echo 'sleep 20' >tests/x/run.sh
git commit -qam slow
start=$SECONDS
expect 0 'WARNING: tests did not run to the end (rc=124)' env AAIF_PUSH_TEST_LIMIT=1 bin/hooks/pre-push < <(push_input)
(( SECONDS - start < 10 ))
