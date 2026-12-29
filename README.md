# Workstation Connect

A small reusable Codex skill for research workstations connected through SSH. It standardizes the connection profile, safe preflight, file transfer and detached Linux job handoff. It works with OpenSSH on Windows/macOS/Linux and Python 3.8+; the optional detached-job helper runs on Linux using Bash and nohup. Existing schedulers (e.g. Slurm) should take precedence.

**No passwords, private keys, user identities or real server addresses are included.** Each user creates their own trusted OpenSSH alias and authentication via their administrator-approved process.

## Install in Codex

Ask Codex to install the `workstation-connect` folder in the repository as a user-level skill. Or copy the whole folder to `$HOME/.agents/skills/workstation-connect`, the current documented [user-level discovery location](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills). Older builds may also discover skills under `$CODEX_HOME/skills`; verify discovery in your installed version rather than installing duplicate copies. Restart/refresh Codex if the skill is not immediately visible. It can be invoked as `$workstation-connect` or discovered normally. To verify cross-project installation, open an unrelated project under the same local OS user, check that the skill is discoverable, and confirm the SSH alias resolves in that environment. Local Windows profiles and keys are not automatically shared with WSL or cloud runners; never copy a private key merely to make an unrelated environment connect.

Then configure a private SSH alias in your local `~/.ssh/config` (see the skill reference). Try:

```
Use workstation-connect to check my authorized lab-workstation SSH profile.
```

The probe confirms exact expected host and account and performs a read-only non-interactive connection. A password prompt or changed host key is an explicit setup blocker, not something to bypass. Non-interactive access needs a separately approved key or other supported authentication.

## Repository

- `workstation-connect/SKILL.md`: agent workflow.
- `workstation-connect/references/`: safe SSH and run procedures.
- `workstation-connect/scripts/probe.py`: Python/OpenSSH preflight.
- `workstation-connect/scripts/remote_job.sh`: optional Linux detached foreground-command runner with receipts.
- `tests/`: local regression tests; they do not access any network or workstation.

Run tests with `python -m unittest discover -s tests -v`. On Linux also run `bash tests/test_remote_job.sh`. GitHub Actions runs both checks. A real workstation must still pass a separate integration check. The helper does not install server software, configure administrator permissions or ensure network access when the client is offline.
