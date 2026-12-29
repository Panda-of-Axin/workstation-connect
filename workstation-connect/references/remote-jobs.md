# Remote computation workflow

## Preflight / stage

1. Check connectivity, expected identity, compute load, available quota and default shell. Use the correct project directory, environment module, solver license and explicit resource budget; inspect the actual environment instead of assuming system-wide packages are present.
2. Create a unique directory below the user's home (or another administrator-approved user-owned location) with `umask 077` and permissions 700. Do not overwrite a prior run. Transfer only required inputs, code and execution manifest via SCP/SFTP. Do not upload login credentials, unrelated research data or entire home directories. Verify size or SHA-256 hashes on destination.
3. Use an existing approved batch scheduler when available. If using a detached fallback, copy `scripts/remote_job.sh` into the run directory, then call:

```bash
# Executed within the remote Linux account, in a new run directory:
bash remote_job.sh start "$(pwd -P)" python3 -B run.py --output results
bash remote_job.sh status "$(pwd -P)"
```

The helper launches the given foreground command with nohup, preserves argv and records logs/status under `.workstation-job/`. The command must terminate with a meaningful exit status, not fork another untracked task. Do not put secrets in command arguments. Set numerical thread limits explicitly, e.g., environment variables or the solver's approved thread flags, before starting. Do not use the entire shared machine unless the administrator/owner has assigned it.

```bash
bash remote_job.sh status "$(pwd -P)"
tail -n 40 .workstation-job/run.log
cat .workstation-job/exit_code
```

For a real takeover, disconnect SSH and reconnect independently; confirm the original job is running or exited with a valid receipt. A foreground user shell, SSH forwarding, local agent, and a detached server process have different lifetimes. A server reboot/shutdown may still kill the job. A running PID alone is not proof of completion. If the helper reports UNKNOWN, investigate the specific saved job before retrying; do not launch duplicates.

## Retrieve

Once the exit code and requested artifacts are verified, copy a stable snapshot to an authorized local path (e.g., SCP from Windows, or an approved SFTP client). Open or hash representative output after transfer. Do not delete original inputs or results automatically. Return run directory, host/account, exact return command, log location, status and what was checked. The skill does not grant approval to publish outputs or send sensitive artifacts externally.
