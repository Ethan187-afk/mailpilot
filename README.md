# ✉️ mailpilot

**An AI assistant that reads your emails, sorts them, summarizes them and reminds you of deadlines.**
Private by default (the AI runs on your computer), several mailboxes at once, and no terminal needed.

🇫🇷 [Lire en français](README.fr.md)

📖 **New to this? Read the [step-by-step user guide](GUIDE.md).**

<!-- Add screenshots here: docs/today.png, docs/setup.png -->

## What it does

- **Sorts** every email: category, priority 1–5, "action required or not"
- **Summarizes** each one in 1–2 sentences
- **Finds deadlines** ("pay before the 15th", "due Friday") and turns them into real dates
- **Reminds you**: a daily notification, a deadlines list you can tick off or postpone, an export to your calendar (`.ics`)
- **Tidies your mailbox** (optional): files emails into folders (Family, Work…) and sends ads to the Trash. Important emails never move, nothing is deleted permanently, every action can be undone
- **Several mailboxes** (Gmail, iCloud, Yahoo…) in one place
- **Yours to adapt**: tell it in plain words what matters to you ("my boss is always urgent")

## Install — no terminal needed

| | |
|---|---|
| 🍎 **Mac** (Apple silicon) | Download `mailpilot-macos.dmg` from the [latest release](https://github.com/Ethan187-afk/mailpilot/releases/latest), drag **mailpilot** to *Applications*. **First launch:** right-click the app → **Open** → **Open** (the app isn't signed with a paid Apple certificate, so macOS asks once). |
| 🪟 **Windows** | Download `mailpilot-windows.zip`, right-click → *Extract all*, open the folder and double-click **mailpilot.exe**. If Windows shows a blue warning: **More info → Run anyway** (the app isn't signed with a paid certificate). |

Your browser opens on a **setup assistant** (about 3 minutes):

1. **Language**: English or Français.
2. **Your mailbox**: pick Gmail, iCloud or Yahoo. The assistant gives you the exact steps (and the right link) to create an **app password** — a special code that gives limited access to your mailbox. A *Test the connection* button tells you right away if it works.
3. **Your AI**: *Private & free* (runs on your computer with [Ollama](https://ollama.com); the assistant downloads the model for you, about 5 GB) or *Simple & accurate* (Claude with your API key — your emails' text is sent to Anthropic).
4. **Make it yours**: instructions in plain language, categories, how far back to look.
5. **Daily reminder**: pick a time, get a notification with your deadlines.

Everything can be changed later in the **Settings** tab. No files to edit.

## Privacy

| | |
|---|---|
| Where is the AI? | **Local (Ollama)**: on your computer, nothing leaves it. **Claude / OpenAI**: the text of each email is sent to that service. The assistant says so clearly. |
| Can it change my mailbox? | Only if you turn on *Filing*, and only to move emails (folders, Trash). Never permanent deletion, never sending. Every action is in the Activity tab with an Undo button. |
| Where is my password? | In your system's secure vault (macOS Keychain, Windows DPAPI-protected file). Never in a settings file, never shown again in the interface. |
| Is the interface exposed to the network? | No. It only listens on `127.0.0.1` (your computer), checks the request's host, and requires a random token for any change. |
| Can a malicious email trick the AI? | Email text is treated as data, never as instructions, and a promotional email can't raise its own priority (enforced in code, not just in the prompt). Try it: the *sample emails* contain a booby-trapped one. |

## FAQ

**What is an app password, and why not my normal one?**
Google, Apple and Yahoo don't let other programs use your real password. An app password is a separate code you can revoke at any time without changing your real password.

**Which AI should I pick?**
Start with *Private & free* if your computer is from the last ~5 years. If results feel imprecise (small local models make mistakes on dates and security alerts) or the computer is slow, switch to *Simple & accurate* in Settings.

**Nothing happens at the scheduled time.**
The computer must be on, and Ollama running if you use the local AI. Check the log (`~/Library/Logs/mailpilot.log` on Mac, `%LOCALAPPDATA%\mailpilot\mailpilot.log` on Windows).

**Outlook / Microsoft 365?**
Microsoft turned off app passwords for IMAP on many accounts, so it is *experimental*. Secure sign-in (OAuth) is on the roadmap.

**How do I quit?**
Settings → *Quit mailpilot*.

## For developers

Python ≥ 3.11, **no dependencies** (standard library only).

```bash
pip install -e .
mailpilot            # opens the interface
mailpilot run        # analyze new emails from the command line
mailpilot --help     # digest, deadlines, ics, notify, daily, schedule, set-password...
```

Settings live in `config.toml` (macOS: `~/Library/Application Support/mailpilot`, Windows: `%APPDATA%\mailpilot`, Linux: `~/.config/mailpilot`) — see [`config.example.toml`](config.example.toml). A `./mailpilot.toml` takes precedence.

```
src/mailpilot/
  analyzer.py   prompt, JSON parsing, safety rules (priority caps)   llm.py       Ollama / Anthropic / OpenAI-compatible
  sources.py    IMAP (read-only), .eml                             store.py     SQLite (emails, deadlines)
  web.py        local HTTP API    web_ui.py  the single-page UI (FR/EN)   secrets.py   OS vaults
  schedule.py   launchd / Task Scheduler / cron   settings.py   validated settings   cli.py   commands
```

```bash
python -m unittest discover -s tests -v     # Node is optional: it runs a fake-DOM test of the UI
```

Add a language: translate the `I18N` object in `web_ui.py` (a test checks every key exists in each language). Add an AI provider: ~15 lines in `llm.py`.
Releases are built by GitHub Actions when you push a tag (`git tag v0.3.0 && git push --tags`).

## Roadmap

- [ ] Sign in with Google / Microsoft (no app password)
- [ ] Signed & notarized installers; a proper Windows installer
- [ ] Draft replies (never sent automatically)
- [ ] Linux packaging, more languages

## License

MIT
