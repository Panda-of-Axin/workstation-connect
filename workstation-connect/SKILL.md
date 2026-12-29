---
name: workstation-connect
description: Reuse an authorized SSH workstation across research and software projects; verify host/account, stage project inputs, launch detached Linux jobs, inspect results and retrieve artifacts. 适用于组内工作站、SSH/SFTP、远程计算与后台任务。Never use it to connect to an unapproved host.
---

# Workstation Connect

Use an existing, user-approved OpenSSH connection profile. A skill is not a credential store and does not grant network access or new permissions.

## Connect

1. Identify the requested workstation's SSH alias and expected host/login from the user's own SSH config, active authorized session, or explicit direction. Never assume an alias identifies a particular server. On a Dot or cloud task, attach the authorized computer that can reach the private network first; the campus/private network may not be reachable from the cloud.
2. If the alias is not configured, use [SSH setup](references/ssh-setup.md). Keep machine-specific addresses, usernames, credentials and keys outside this repository. Do not create an account or permanent key authorization without the user's explicit approval and any required administrator approval.
3. Run `python scripts/probe.py ALIAS --expect-host HOST --expect-user USER` from the skill directory, substituting the approved values. Use `--config-only` to verify resolved config without connecting. The probe performs one read-only, non-interactive SSH connection with strict host-key checking. On authentication/host-key/network failure, return the actual blocker; never guess passwords, disable verification or retry unapproved credentials. For interactive login use `ssh ALIAS`.
4. Once verified, use `ssh ALIAS` or SFTP/SCP. Distinguish local PowerShell/bash from the remote Linux shell. Check availability of necessary executable, version, disk/CPU/GPU resources and group policy before starting; a shared workstation's free capacity is not an exclusive allocation.

## Run and retrieve

For data transfer and a detached computation, read [remote jobs](references/remote-jobs.md). Prefer an existing scheduler or validated job manager when available; use the supplied Linux Bash job wrapper as a lightweight fallback. Use an unused user-owned private run directory, transfer only approved files, do not modify original project or system software. Use finite resource limits consistent with workload and lab policy. Do not use sudo, alter firewalls, change other users' jobs or access their GUI sessions. Never send group research data to an unrelated service.

A local assistant may stop when the laptop sleeps; only the already-launched detached remote process continues independently. Verify its status after SSH disconnect and retain the run directory, receipt and return command. Before claiming completion, check exit code and the actual expected output/quality. Reconnect to the recorded run instead of launching a duplicate. A missing heartbeat is not proof of successful termination.

For a remote GUI, confirm the user's own assigned VNC/RDP session and authentication with the administrator; a reachable port is not proof that it belongs to the user. Prefer encrypted access via the existing SSH connection.
