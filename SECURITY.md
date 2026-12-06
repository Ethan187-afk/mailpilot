# Security

mailpilot handles sensitive data (your emails, an app password, possibly an API key). What it does and doesn't do:

- **Reading is read-only** (IMAP `readonly`, `BODY.PEEK`). **Filing is opt-in**: only if you turn on *Filing* does mailpilot open the mailbox in write mode, and only to **move** emails (to a folder, the Trash or the Archive). It never sends email, never deletes permanently, never edits an email. Important emails (high priority, "to handle", protected categories or senders) are never moved, and that rule is enforced in code, not by the AI. Every move is logged and can be undone. Note: an app password gives full access to your mailbox, so keep it private.
- **Secrets** live in the OS vault (macOS Keychain; on Windows a DPAPI-encrypted file; on Linux a `chmod 600` file, which is *not* encrypted yet). They are never written to `config.toml` and never returned by the local API.
  *Known limitation:* on macOS the `security` tool receives the secret as a command-line argument, visible for a fraction of a second to other processes of the **same user account**.
- **Local interface**: bound to `127.0.0.1`, `Host` header checked (DNS rebinding), random per-run token required for every change (CSRF), strict Content-Security-Policy, and email content is only ever rendered as text.
- **Prompt injection**: email content is treated as data, and the model's output is sanitized in code (unknown categories, out-of-range priorities, invalid dates are discarded; promotions and spam can't be promoted or flagged as actionable).
- **Cloud AI**: if you choose Claude/OpenAI, the text of your emails is sent to that provider.
- **Installers** are not code-signed yet (macOS Gatekeeper / Windows SmartScreen warn on first launch).

Found a vulnerability? Please use GitHub's **private vulnerability reporting** (Security tab → *Report a vulnerability*) rather than a public issue.
