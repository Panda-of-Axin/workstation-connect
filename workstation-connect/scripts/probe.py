#!/usr/bin/env python3
"""Verify an explicitly approved OpenSSH profile without touching credentials."""
import argparse
import re
import shutil
import subprocess
import sys

ALIAS = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
REMOTE_PROBE = """printf 'IDENTITY_USER=%s\\n' "$(id -un)"
printf 'IDENTITY_HOST=%s\\n' "$(hostname)"
printf 'IDENTITY_HOME=%s\\n' "$HOME"
printf 'STORAGE\\n'; df -h "$HOME"
printf 'CPU_LOGICAL '; nproc 2>/dev/null || true
free -h 2>/dev/null | head -n 2 || true
for app in python3 codex tmux nohup sbatch matlab comsol pw.x cp2k nvidia-smi; do
    found=$(command -v "$app" 2>/dev/null || true)
    printf '%s %s\\n' "$app" "${found:-not-on-PATH}"
done"""


def parse_config(text):
    wanted = {"hostname", "user", "port", "stricthostkeychecking"}
    result = {}
    for line in text.splitlines():
        parts = line.split(maxsplit=1)
        if len(parts) == 2 and parts[0].lower() in wanted:
            result[parts[0].lower()] = parts[1].strip()
    return result


def verify_config(config, host, user, port):
    return (config.get("hostname", "").lower() == host.lower()
            and config.get("user") == user
            and config.get("port") == str(port))


def found_user(output):
    for line in output.splitlines():
        if line.startswith("IDENTITY_USER="):
            return line.partition("=")[2].strip()
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("alias", help="approved OpenSSH host alias")
    p.add_argument("--expect-host", required=True, help="exact approved HostName")
    p.add_argument("--expect-user", required=True, help="exact approved remote account")
    p.add_argument("--expect-port", type=int, default=22)
    p.add_argument("--config-only", action="store_true", help="do not open a network connection")
    args = p.parse_args(argv)
    if not ALIAS.fullmatch(args.alias):
        p.error("use a simple SSH alias (letters, digits, dot, underscore, hyphen)")
    if not 1 <= args.expect_port <= 65535:
        p.error("invalid port")
    ssh = shutil.which("ssh")
    if not ssh:
        print("PREFLIGHT NOT VERIFIED: OpenSSH client not found.", file=sys.stderr)
        return 2
    try:
        cfg = subprocess.run([ssh, "-G", args.alias], capture_output=True, text=True,
                             timeout=10, check=False, errors="replace")
        if cfg.returncode != 0:
            print("PREFLIGHT NOT VERIFIED: cannot resolve SSH config.", file=sys.stderr)
            return 3
        config = parse_config(cfg.stdout)
        if not verify_config(config, args.expect_host, args.expect_user, args.expect_port):
            print("PREFLIGHT REFUSED: resolved host/account/port does not match approval.", file=sys.stderr)
            return 4
        print("PROFILE VERIFIED {}@{}:{}".format(config["user"], config["hostname"], config["port"]))
        if args.config_only:
            return 0
        # BatchMode forbids password prompts; host-key verification is forced.
        reply = subprocess.run([ssh, "-T", "-o", "BatchMode=yes", "-o", "ConnectionAttempts=1",
                                "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=yes",
                                args.alias, REMOTE_PROBE], capture_output=True, text=True,
                               timeout=30, check=False, errors="replace")
        if reply.returncode:
            print("PREFLIGHT NOT VERIFIED (SSH exit {}). {}".format(
                  reply.returncode, reply.stderr.strip()[:500]), file=sys.stderr)
            return 5
        if found_user(reply.stdout) != args.expect_user:
            print("PREFLIGHT REFUSED: remote account mismatch.", file=sys.stderr)
            return 6
        print(reply.stdout, end="" if reply.stdout.endswith("\n") else "\n")
        print("PREFLIGHT VERIFIED: read-only SSH connection succeeded.")
        return 0
    except (subprocess.TimeoutExpired, OSError) as exc:
        print("PREFLIGHT NOT VERIFIED: {}".format(type(exc).__name__), file=sys.stderr)
        return 7


if __name__ == "__main__":
    sys.exit(main())
