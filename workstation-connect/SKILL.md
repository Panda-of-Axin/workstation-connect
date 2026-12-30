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

## Resource-aware parallelism

Use the workstation efficiently within its shared-resource allocation. Do not choose a permanently conservative fixed thread or job count when there is spare capacity.

- Before a substantial batch, sample current CPU utilization/load, physical cores and logical CPUs (including affinity/cgroup limits), available RAM, GPU utilization/VRAM, free disk and any configured scheduler/solver license limits. Check group policy; a quiet machine or hidden process list is not evidence that all resources are reserved for this user.
- For independent wavelengths, thicknesses, structures, seeds or other cases, prefer bounded case-level concurrency over assigning all logical CPUs to one solver. For expensive workloads, benchmark representative cases at a few sensible thread counts (e.g. 8/16/24, scaled to the actual machine), recording wall time, completed cases per hour, peak RAM/VRAM and numerical equivalence. For short tasks use existing timing data rather than adding costly benchmarks. Select the configuration with best verified throughput.
- Set explicit per-job thread/rank limits, account for nested BLAS/OpenMP/MPI threads, license-slot consumption, and aggregate memory including a safety margin. If the lab policy and current headroom permit, start a bounded group (e.g. four 16-thread independent jobs on a sufficiently large shared server), then increase or decrease only as measurements justify. Do not hard-code this example as a minimum or use all resources blindly.
- Recheck utilization during long runs and before launching a new wave; stop increasing concurrency if another workload appears, CPU is saturated, memory/VRAM or storage is strained, licensing fails, or throughput worsens. Reduce or defer *new* launches rather than interrupting another user's job. Record the chosen resource budget and measurements in the run manifest. No additional compute or account permissions are implied by the skill.

## Run and retrieve

For data transfer and a detached computation, read [remote jobs](references/remote-jobs.md). Prefer an existing scheduler or validated job manager when available; use the supplied Linux Bash job wrapper as a lightweight fallback. Use an unused user-owned private run directory, transfer only approved files, do not modify original project or system software. Use finite resource limits consistent with workload and lab policy. Do not use sudo, alter firewalls, change other users' jobs or access their GUI sessions. Never send group research data to an unrelated service.

A local assistant may stop when the laptop sleeps; only the already-launched detached remote process continues independently. Verify its status after SSH disconnect and retain the run directory, receipt and return command. Before claiming completion, check exit code and the actual expected output/quality. Reconnect to the recorded run instead of launching a duplicate. A missing heartbeat is not proof of successful termination.

For a remote GUI, confirm the user's own assigned VNC/RDP session and authentication with the administrator; a reachable port is not proof that it belongs to the user. Prefer encrypted access via the existing SSH connection.
