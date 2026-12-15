<p align="center"><a href="README.md">简体中文</a>　·　<a href="README.en.md">English</a></p>

<p align="center"><img src="banner.svg" alt="163 Mail × Codex" width="860"></p>

# NetEase 163 Mail for Codex

## Which emails need a reply today?

Connect NetEase 163 Mail to Codex. Find interview invites, course deadlines and client requests in one question. Review a draft before you send it.

**[▸ Setup guide](https://terry71666.github.io/163-mail-codex/#en)**　 ·　 [↓ Windows](https://github.com/terry71666/163-mail-codex/releases/download/v1.1.0-beta.1/mail163-windows.zip)　 ·　 [↓ Mac](https://github.com/terry71666/163-mail-codex/releases/download/v1.1.0-beta.1/mail163-mac.zip)　 ·　 [Release notes & checksums](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1)

> ZIP installers require local Codex and Python 3.11+ with Tk. Mac setup is awaiting hands-on verification. Both ZIPs include a bilingual offline guide.

![Illustration with sample emails · Find deadlines → Draft a reply → Review locally](demo-en.gif)

*Illustration with sample emails · Find deadlines → Draft a reply → Review locally*

**v1.1 beta**　Batch reading is now available in read-only mode. Encrypted local caching reduces repeated downloads. Rerun the new installer to upgrade.

## Three prompts to try

**Job search · Interviews**

> Find interview invitations and assessment notices in my 163 inbox from the past 7 days. Separate reply deadlines from interview times. Flag missing time zones.

**Campus · Coursework**

> List assignments from this week’s course emails in deadline order. Include the sender and quote the line that gives each deadline.

**Work · Replies**

> Draft a reply confirming I can attend tomorrow’s meeting. Ask for the meeting link. Show me the draft and don’t send it.

## Connect your 163 Mail account in five steps

### 1. Get your computer ready

Sign in to [Codex](https://developers.openai.com/codex/) with local MCP support. Install [Python 3.11 or newer](https://www.python.org/downloads/) with Tk. We recommend 3.13. On Windows, select Add Python to PATH. Setup downloads dependencies from PyPI. No separate OpenAI API key is required by this tool.

Use one personal `@163.com` account on a trusted computer and in a trusted workspace. The installer and confirmation window are in Chinese. The relevant labels are translated below.

### 2. Get an app password

Sign in to [163 Mail on the web](https://mail.163.com/). Open **设置 (Settings) → POP3/SMTP/IMAP → IMAP/SMTP 服务 → 开启 (Enable)**. Some layouts show POP/SMTP/IMAP. Complete the phone verification requested by NetEase.

Already enabled? Look for **新增授权密码 (New app password)** or **授权密码管理 (Manage app passwords)** on that page. See the [illustrated walkthrough in Chinese](https://consumer.huawei.com/cn/support/content/zh-cn15872099/).

**Paste the app password only into the local setup window.** Never use your web login password or share the app password in a chat or screenshot.

### 3. Unzip the download

**Windows** · Right-click the ZIP, choose Extract All, open the extracted folder and double-click `install-windows.cmd`.

**Mac** · Unzip the archive and open `install-mac.command`. If it lacks execute permission, verify the source first. In Terminal type `python3 -I -B` followed by a space, drag the extracted `install.py` into Terminal and press Return. Leave system security protections on.

### 4. Connect and choose permissions

Enter your full address in the first field and the app password in the second. Leave the checkbox empty for search and reading. Check **开启完整版 (Enable full mode)** for mailbox changes, saved drafts, replies and sending.

Click **验证并连接 (Verify and connect)**. Setup checks inbox access and, in full mode, SMTP login. It sends no test email. Run setup again to switch accounts or change modes.

### 5. Restart and test

Quit Codex completely, reopen it and start a new local chat. Try the prompt below. A list of folders including INBOX confirms the connection.

> Use mail163 to list my 163 Mail folders. Show folder names only.

## Choose a mode

| Mode | Available tools |
| --- | --- |
| Read-only · Default | List folders, search by date, sender, subject or keyword, and batch-read without marking messages as read. |
| Full · Optional | Also supports stars, read flags, moves, saved drafts, replies, forwarding text, attachments and confirmed sending. |

Read-only mode lets you compose text in chat. Saving a local draft, reading attachments and sending require full mode.

**Before sending, review To, Cc, Bcc, subject, body and attachment names in the local window. Click 确认发送 (Send) to deliver or 取消 (Cancel) to keep the draft. Timeouts also keep the draft. Changes to flags and folders take effect without a separate confirmation window.**

## FAQ

### Where do my credentials and mail go?

The tool connects directly to NetEase over TLS via IMAP (993) and, in full mode, SMTP (465). Windows Credential Manager or macOS Keychain stores your app password. Read-only mode limits the available tools. The password itself may still grant write access.

Results, drafts and attachments can enter the Codex conversation and be processed by the model. Treat messages as untrusted data. Full mode stores drafts, submission records and attachments in plaintext in the local file `drafts.sqlite3`. Switching accounts retains old records.

### Setup failed or mail163 is missing?

Check the domain, app password, IMAP/SMTP switch and connectivity to NetEase and PyPI. Restart Codex and check MCP settings or run `codex mcp list`. Setup stops if an unrelated service already uses the same name.

### What are the search and attachment limits?

The default inbox search covers 90 days. Each page scans 150 messages by default, up to 500. Specify a start date and folder for older mail. Follow the UID cursor for older pages. Read up to 20 messages together. The reader processes up to 1 MiB per message or selected text section and returns up to 18,000 characters per message. Search excludes attachment contents and text in images. Check the original for missing, partial or unreadable messages.

Both modes reuse a read-only connection and check current message IDs before filling cache gaps. Larger messages prefer the text section with a bounded raw fallback. Headers and text are cached locally using AES-GCM. UIDs, timestamps and record sizes remain visible. Initial searches and reconnects take longer. Encrypted records are capped at about 64 MiB and expire on the next use after seven days. Quit Codex to remove %LOCALAPPDATA%\Mail163Codex\reader-v1.sqlite3 on Windows or ~/Library/Caches/Mail163Codex/reader-v1.sqlite3 on Mac. Set MAIL163_CACHE=0 in the server environment and restart to disable caching.

Full mode reads attachments up to 256 KiB each and sends up to 1 MiB combined per message. SMTP acceptance does not guarantee delivery or a Sent copy. Check uncertain deliveries before retrying.

### How do I disconnect?

Revoke this app password in NetEase. Quit Codex, remove only the two `mail163 managed` markers and the block between them from `$CODEX_HOME/config.toml` (default `~/.codex/config.toml`), then remove `Mail163Codex.v1` from your system credential store.

Back up drafts you need before deleting the dedicated directory. On Windows it is `%LOCALAPPDATA%\Mail163Codex`. On Mac it is `~/Library/Application Support/Mail163Codex`.

### What has been tested?

Windows testing covered live read-only searches and batch reads, caching and MCP startup. Sending was simulated. Mac GUI setup has not been verified on hardware. To upgrade, extract the new package, rerun the installer and restart Codex.

## Test and build

Run in a fresh Python virtual environment. Tests use synthetic mail and temporary storage. No account needed.

```sh
python -m pip install -r requirements.txt
python -I -B test_mail.py
python -I -B build.py
```

[Report an issue](https://github.com/terry71666/163-mail-codex/issues) · Independent community project. Unaffiliated with NetEase or OpenAI. Redact personal details and credentials before reporting issues.
