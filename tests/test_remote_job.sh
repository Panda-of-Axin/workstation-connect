#!/usr/bin/env bash
set -euo pipefail
launcher=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../workstation-connect/scripts" && pwd -P)/remote_job.sh
tmp=$(mktemp -d)
# Only the test-owned temporary directory is removed.
trap 'rm -rf -- "$tmp"' EXIT
for wanted in 0 7; do
    d="$tmp/job-$wanted"
    mkdir -m 700 "$d"
    bash "$launcher" start "$d" bash -c 'sleep 1; printf "actual-work\n"; exit "$1"' _ "$wanted"
    # A duplicate launch must refuse without changing original input/receipts.
    if bash "$launcher" start "$d" bash -c 'exit 99'; then
        echo "Duplicate run was incorrectly accepted" >&2
        exit 1
    fi
    for i in $(seq 1 50); do
        [[ -s "$d/.workstation-job/exit_code" ]] && break
        sleep .2
    done
    actual=$(cat "$d/.workstation-job/exit_code")
    [[ "$actual" == "$wanted" ]]
    grep -q actual-work "$d/.workstation-job/run.log"
    status=$(bash "$launcher" status "$d")
    grep -q "STATE=EXITED" <<< "$status"
    grep -q "EXIT_CODE=$wanted" <<< "$status"
done
echo "Detached job receipt, exit code and duplicate checks passed."
