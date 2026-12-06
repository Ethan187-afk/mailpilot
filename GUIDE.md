# mailpilot — User guide

🇫🇷 [Lire en français](GUIDE.fr.md)

No technical knowledge needed. Pick your computer below.

## 1. Install

### 🍎 Mac (Apple silicon: M1, M2, M3, M4…)
1. Open the [Releases page](https://github.com/Ethan187-afk/mailpilot/releases/latest) and download **mailpilot-macos.dmg**.
2. Open the file and drag **mailpilot** into **Applications**.
3. **First launch only:** open *Applications*, **right-click** mailpilot → **Open** → **Open**.
   (macOS warns about apps without a paid Apple certificate. This is expected.)

### 🪟 Windows
1. Download **mailpilot-windows.zip** from the [Releases page](https://github.com/Ethan187-afk/mailpilot/releases/latest).
2. Right-click the file → **Extract all**.
3. Open the new folder and double-click **mailpilot.exe**.
4. If a blue "Windows protected your PC" box appears: **More info → Run anyway**.

### 🐧 Linux, or an Intel Mac
No installer yet. You need [Python 3.11+](https://www.python.org/downloads/), then in a terminal:
```bash
git clone https://github.com/Ethan187-afk/mailpilot.git
cd mailpilot
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
mailpilot
```
Next time: `cd mailpilot && source .venv/bin/activate && mailpilot`.

## 2. First launch: the setup assistant (about 3 minutes)

Your web browser opens by itself on a page that guides you. It runs **on your computer only**; nothing is put online.

1. **Language** — English or Français.
2. **Mailbox** — choose Gmail, iCloud or Yahoo and follow the on-screen steps to create an **app password**
   (a separate code that gives mailpilot limited, revocable access; your real password is never used).
   Click **Test the connection**.
3. **AI** — two choices:
   - **Private & free**: runs on your computer with [Ollama](https://ollama.com). Install Ollama first, then the assistant downloads the model (about 5 GB, once). Nothing leaves your computer.
   - **Simple & accurate**: Claude. Paste an API key from [console.anthropic.com](https://console.anthropic.com). The text of your emails is sent to Anthropic.
   Not sure? Start with *Private & free*; you can switch later.
4. **Make it yours** — write in plain words what matters ("my boss is always urgent", "ignore promotions"), tweak categories, choose how many days to look back.
5. **Daily reminder** — pick a time. You get a notification with your deadlines.

The assistant also asks whether mailpilot may **tidy your mailbox** (folders per category, ads to the Trash). Important emails never move, nothing is deleted for good, and every move can be undone from the **Activity** tab.

You can add **several mailboxes** (step 2, *Add a mailbox*).

At the end, click **Analyze my emails** (or **Try with sample emails** to see it work without touching your mailbox).

## 3. Everyday use

- **Today**: what needs your attention first.
- **Mails**: everything sorted, searchable; fix a wrong sort with *Fix the sort*.
- **Activity**: preview what would be filed, apply it, and **undo** any action.
- **Deadlines**: tick as done, postpone, add your own, export to your calendar.
- **Settings**: change anything from the setup. No file to edit.

To close mailpilot: **Settings → Quit mailpilot**. The daily reminder keeps working when it is closed.
To open it again: launch the app like any other.

## 4. Problems

| Problem | Fix |
|---|---|
| "Wrong password" | Use the **app password**, not your normal one. Check that IMAP is enabled (Gmail: Settings → Forwarding and POP/IMAP). |
| "Can't reach the AI" | Open the Ollama app, or switch to Claude in Settings. |
| "Model not downloaded" | Settings → AI → **Download the model**. |
| No reminder at the set time | The computer must be on. If you use Ollama, it must be running. |
| Results look inaccurate | Small local models make mistakes on dates. Switch to Claude in Settings. |
| Outlook / Microsoft 365 | Experimental: Microsoft blocks app passwords on many accounts. |
| Something else | Look at the log (Mac: `~/Library/Logs/mailpilot.log`, Windows: `%LOCALAPPDATA%\mailpilot\mailpilot.log`) and [open an issue](https://github.com/Ethan187-afk/mailpilot/issues). Never paste your passwords or emails. |

## 5. Uninstall
Delete the app. To remove your data too: Mac `~/Library/Application Support/mailpilot`, Windows `%APPDATA%\mailpilot` and `%LOCALAPPDATA%\mailpilot`. Turn off the reminder first in **Settings → Automatic reminder**.
