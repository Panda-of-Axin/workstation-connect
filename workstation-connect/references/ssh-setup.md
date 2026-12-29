# SSH profile and optional key setup

Use the user's existing OpenSSH client. An SSH alias is portable across projects, but the config is personal, not a file to commit. Inspect existing config and preserve every unrelated entry. The first connection must verify server key fingerprints with the system administrator or the user's already trusted records. Never automatically accept a changed key or turn off host-key checking.

Example (replace placeholders with the approved endpoint):

```sshconfig
Host lab-workstation
    HostName <approved-host>
    User <your-linux-account>
    Port 22
    ConnectTimeout 8
    ServerAliveInterval 30
    ServerAliveCountMax 3
    StrictHostKeyChecking yes
```

Config location: Windows `%USERPROFILE%\.ssh\config` or macOS/Linux `~/.ssh/config`. Verify the effective `hostname`, `user`, and `port` with `ssh -G lab-workstation`. For ordinary manual use, `ssh lab-workstation` prompts if required. Verify and record the host key once through an authorized interactive connection.

## Non-interactive authentication

Alias setup alone does not make login passwordless. For automated connections ask whether the user and administrator permit a **dedicated SSH key**, and explain that adding its public key to the remote account creates durable login authorization. Proceed only after explicit approval of the target account and public-key enrollment. The user should enter any password/passphrase in their own terminal or approved secure handoff, not in chat, logs, prompts, source code or environment variables. Never copy a private key or existing credential to the server or a code repository.

Recommended: generate a dedicated Ed25519 key on the trusted client, with passphrase and a user-unlocked SSH agent where available. Use a fresh file name; never overwrite a key. Example:

```powershell
ssh-keygen -t ed25519 -f "$HOME\.ssh\lab-workstation_ed25519"
```

Add only the generated **public** .pub key to the user's own authorized_keys using their approved administrator procedure or an idempotent user-authorized enrollment. Preserve existing keys and ownership, use directory mode 700 and file mode 600; no sudo. Set `IdentityFile` and `IdentitiesOnly yes` for the specific alias if appropriate. Do not enable an agent service or persist access without approval. Test one `ssh -o BatchMode=yes -o StrictHostKeyChecking=yes lab-workstation 'id -un; hostname'` and check expected account. If only the user can unlock their key, do not promise unattended connectivity while it is locked. Revoke by removing precisely the enrolled public key with approval, never truncate the file.

When the private network cannot be reached, stop and use the user's approved VPN or a connected computer on the network. Never expose SSH or VNC to the public Internet as a workaround.
