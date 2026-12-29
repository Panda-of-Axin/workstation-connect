#!/usr/bin/env bash
# Lightweight Linux job launcher. A caller must explicitly choose a new private working directory.
set -u
umask 077

usage() {
    echo "Usage: bash remote_job.sh start RUN_DIR COMMAND [ARG ...]"
    echo "       bash remote_job.sh status RUN_DIR"
}

fail() { printf '%s\n' "$*" >&2; exit 2; }
atomic() {
    local out="$1" value="$2" tmp="$1.tmp.$$"
    printf '%s\n' "$value" > "$tmp" && mv -f -- "$tmp" "$out"
}

[[ $# -ge 2 ]] || { usage; exit 2; }
mode="$1"; shift
dir="$1"; shift
[[ -d "$dir" ]] || fail "Run directory must already exist."
dir=$(cd -- "$dir" && pwd -P) || fail "Run directory unavailable."
[[ -O "$dir" && -w "$dir" ]] || fail "Run directory must be owned and writable by the current user."
state="$dir/.workstation-job"
self=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)/$(basename -- "${BASH_SOURCE[0]}")
case "$mode" in
    start)
        [[ $# -ge 1 ]] || fail "A foreground command is required."
        command -v nohup >/dev/null || fail "nohup not available."
        mkdir -m 700 -- "$state" 2>/dev/null || fail "Run already has a receipt; use status. No duplicate submitted."
        {
            printf 'started_utc='; date -u +%FT%TZ
            printf 'user='; id -un
            printf 'host='; hostname
            printf 'command='; printf '%q ' "$@"; printf '\n'
        } > "$state/manifest"
        atomic "$state/state" "STARTING" || fail "Unable to write start receipt."
        nohup bash "$self" worker "$dir" "$@" < /dev/null > "$state/run.log" 2>&1 &
        launch_pid=$!
        atomic "$state/launch_pid" "$launch_pid"
        printf 'ACCEPTED run=%s launcher_pid=%s\n' "$dir" "$launch_pid"
        printf 'Inspect with: bash %q status %q\n' "$self" "$dir"
        ;;
    worker)
        [[ $# -ge 1 && -d "$state" && -f "$state/manifest" ]] || fail "Start with the start command."
        # Prevent a second worker starting within the same run.
        mkdir -- "$state/worker.lock" 2>/dev/null || fail "A worker already claimed this run."
        atomic "$state/worker_pid" "$$" || fail "Cannot write worker receipt."
        if [[ -r "/proc/$$/stat" ]]; then
            # Field 22 uniquely separates a reused PID from an older worker when available.
            raw=$(cat "/proc/$$/stat")
            after="${raw##*) }"
            set -- "$@" # Preserve user argument vector.
            birth=$(printf '%s\n' "$after" | awk '{print $20}')
            atomic "$state/worker_birth" "$birth"
        fi
        atomic "$state/state" "RUNNING" || fail "Cannot write state."
        cd -- "$dir" || fail "Cannot enter run directory."
        "$@"
        rc=$?
        atomic "$state/finished_utc" "$(date -u +%FT%TZ)"
        atomic "$state/exit_code" "$rc"
        atomic "$state/state" "EXITED"
        exit "$rc"
        ;;
    status)
        [[ $# -eq 0 && -d "$state" && -O "$state" ]] || fail "No owned run receipt."
        printf 'RUN_DIR=%s\n' "$dir"
        if [[ -f "$state/exit_code" ]]; then
            read -r rc < "$state/exit_code"
            [[ "$rc" =~ ^[0-9]+$ ]] || fail "Invalid exit code receipt."
            printf 'STATE=EXITED\nEXIT_CODE=%s\n' "$rc"
            [[ -f "$state/finished_utc" ]] && printf 'FINISHED_UTC=%s\n' "$(cat "$state/finished_utc")"
            exit 0
        fi
        if [[ -f "$state/worker_pid" ]]; then
            read -r pid < "$state/worker_pid"
            if [[ "$pid" =~ ^[1-9][0-9]*$ ]] && kill -0 "$pid" 2>/dev/null; then
                if [[ -f "$state/worker_birth" && -r "/proc/$pid/stat" ]]; then
                    raw=$(cat "/proc/$pid/stat")
                    after="${raw##*) }"
                    birth=$(printf '%s\n' "$after" | awk '{print $20}')
                    procstate=$(printf '%s\n' "$after" | awk '{print $1}')
                    if [[ "$birth" == "$(cat "$state/worker_birth")" && "$procstate" != Z ]]; then
                        printf 'STATE=RUNNING\nPID=%s\n' "$pid"; exit 0
                    fi
                else
                    printf 'STATE=UNKNOWN\nPID=%s\nReason: process identity unavailable.\n' "$pid"; exit 1
                fi
            fi
        fi
        printf 'STATE=UNKNOWN\nReason: no completion receipt or verified live worker. Inspect log before retrying.\n'
        exit 1
        ;;
    *) usage; exit 2 ;;
esac
