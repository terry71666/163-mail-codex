<p align="center"><a href="README.md">简体中文</a>　·　<a href="README.en.md">English</a></p>

<p align="center"><img src="banner.svg" alt="163 Mail × Codex" width="860"></p>

# NetEase 163 Mail for Codex

## Which emails need a reply today?

Connect NetEase 163 Mail to Codex. Find interview invites, course deadlines and client requests in one question. Review a draft before you send it.

**[Open setup guide](https://terry71666.github.io/163-mail-codex/#en)**　 ·　 [Release notes and SHA-256](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)　 ·　 [中文指南](https://terry71666.github.io/163-mail-codex/)

| Computer | Desktop download | Open |
| --- | --- | --- |
| Windows x64 | [Get the EXE](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe) | Double-click the download |
| Mac · Apple chip | [Get Apple silicon ZIP](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-macOS-AppleSilicon.zip) | Unzip and drag Mail163.app into Applications |
| Mac · Intel | [Get Intel ZIP](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-macOS-Intel.zip) | Unzip and drag Mail163.app into Applications |

> **No separate Python installation or OpenAI API key required.** Use Codex with local MCP support. On Mac, choose Apple menu → [About This Mac](https://support.apple.com/en-us/116943) and check Chip or Processor.

This community beta has no Windows publisher certificate. The Mac app is ad-hoc signed and has no Apple notarisation. Your system may block it on first launch. Check the source and SHA-256 before opening it and keep system protections on. See [Apple](https://support.apple.com/en-us/102445) and [Microsoft](https://support.microsoft.com/en-us/windows/security/windows-security/app-browser-control-in-the-windows-security-app).

![Illustration with sample emails · Find deadlines → Draft a reply → Review locally](demo-en.gif)

*Illustration with sample emails · Find deadlines → Draft a reply → Review locally*

**v2.0 desktop beta**　The Windows EXE and Mac app include the runtime and a bilingual setup screen. Both support batch reading and encrypted local caching. Read only is the default. Sending requires Manage & send.

## Three prompts to try

**Job search · Interviews**

> Find interview invitations and assessment notices in my 163 inbox from the past 7 days. Separate reply deadlines from interview times. Flag missing time zones.

**Campus · Coursework**

> List assignments from this week’s course emails in deadline order. Include the sender and quote the line that gives each deadline.

**Work · Replies**

> Draft a reply confirming I can attend tomorrow’s meeting. Ask for the meeting link. Show me the draft and don’t send it.

## Connect your 163 Mail account in five steps

### 1. Sign in to Codex

Use [Codex](https://developers.openai.com/codex/) with local MCP support. Connect one personal `@163.com` mailbox on a trusted computer and in a trusted workspace.

### 2. Get an app password

Sign in to [163 Mail on the web](https://mail.163.com/). Open **设置 (Settings) → POP3/SMTP/IMAP → IMAP/SMTP 服务 → 开启 (Enable)**. Some layouts show POP/SMTP/IMAP. Complete the phone verification requested by NetEase.

Already enabled? Look for **新增授权密码 (New app password)** or **授权密码管理 (Manage app passwords)** on that page. See the [illustrated walkthrough in Chinese](https://consumer.huawei.com/cn/support/content/zh-cn15872099/).

**Paste the app password only into the local setup window.** Never use your web login password or share the app password in a chat or screenshot.

### 3. Open the app

**Windows** · Double-click `Mail163-Windows-x64.exe`. After a successful connection, Mail163 saves a copy in your user application directory for Codex.

**Mac** · Unzip your download, drag `Mail163.app` into Applications and open it there. Leave it in place so Codex can find it.

### 4. Connect and choose permissions

Click **English** in the setup window. Enter the full address and NetEase app password. Select **How to get one** for help. Keep **Read only** to search and read. Choose **Manage & send** to organise mail, save drafts and send.

Click **Verify and connect**. This checks inbox access and, in full mode, SMTP login. It sends no test email. Reconnecting replaces the previous binding for this tool.

<details>
<summary>Preview the Windows setup and app password guide</summary>

Captured on a Windows test machine with Manage &amp; send selected. The default is Read only. Mac fonts and window borders may differ.

<p align="center"><img src="previews/setup-en.png" width="46%" alt="Setup with the optional Manage &amp; send mode selected"> <img src="previews/help-en.png" width="46%" alt="The app password guide"></p>

</details>

### 5. Restart and test

Quit Codex completely, reopen it and start a new local chat. Try the prompt below. A list of folders including INBOX confirms the connection.

> Use mail163 to list my 163 Mail folders. Show folder names only.

## Choose a mode

| Mode | Available tools |
| --- | --- |
| Read-only · Default | List folders, search by date, sender, subject or keyword, and batch-read without marking messages as read. |
| Manage & send (full) · Optional | Also supports stars, read flags, moves, saved drafts, replies, forwarding text, attachments and confirmed sending. |

Read-only mode lets you compose text in chat. Saving a local draft, reading attachments and sending require full mode.

**Before sending, review To, Cc, Bcc, subject, body and attachment names in the local window. Click 确认发送 (Send) to deliver or 取消 (Cancel) to keep the draft. Timeouts also keep the draft. Changes to flags and folders take effect without a separate confirmation window.**

## FAQ

### Where do my credentials and mail go?

The tool connects directly to NetEase over TLS via IMAP (993) and, in full mode, SMTP (465). Windows Credential Manager or macOS Keychain stores your app password. Read-only mode limits the available tools. The password itself may still grant write access.

Results, drafts and attachments can enter the Codex conversation and be processed by the model. Treat messages as untrusted data. Full mode stores drafts, submission records and attachments in plaintext in the local file `drafts.sqlite3`. Switching accounts retains old records.

### Setup failed or mail163 is missing?

Check the domain, app password, IMAP/SMTP switch and connectivity to NetEase. Restart Codex and check MCP settings or run `codex mcp list`. Setup stops if an unrelated service already uses the same name.

### What are the search and attachment limits?

The default inbox search covers 90 days. Each page scans 150 messages by default, up to 500. Specify a start date and folder for older mail. Follow the UID cursor for older pages. Read up to 20 messages together. The reader processes up to 1 MiB per message or selected text section and returns up to 18,000 characters per message. Search excludes attachment contents and text in images. Check the original for missing, partial or unreadable messages.

Both modes reuse a read-only connection and check current message IDs before filling cache gaps. Larger messages prefer the text section with a bounded raw fallback. Headers and text are cached locally using AES-GCM. UIDs, timestamps and record sizes remain visible. Initial searches and reconnects take longer. The seven-day cache limit does not limit the age of searchable mail. The cache holds about 64 MiB and clears expired records on the next use. Quit Codex to remove `%LOCALAPPDATA%\Mail163Codex\reader-v1.sqlite3` on Windows or `~/Library/Caches/Mail163Codex/reader-v1.sqlite3` on Mac. Set `MAIL163_CACHE=0` in the server environment and restart to disable caching.

Full mode reads attachments up to 256 KiB each and sends up to 1 MiB combined per message. SMTP acceptance does not guarantee delivery or a Sent copy. Check uncertain deliveries before retrying.

### How do I disconnect?

Revoke this app password in NetEase. Quit Codex, remove only the two `mail163 managed` markers and the block between them from `$CODEX_HOME/config.toml` (default `~/.codex/config.toml`), then remove `Mail163Codex.v1` from your system credential store.

Back up drafts you need before deleting the dedicated directory. On Windows it is `%LOCALAPPDATA%\Mail163Codex`. On Mac it is `~/Library/Application Support/Mail163Codex`.

### How can I check the download?

Compare the SHA-256 with the entry for the exact filename in **SHA256SUMS.txt** on the [release page](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1). Windows PowerShell users can run `Get-FileHash .\Mail163-Windows-x64.exe` in Downloads. On Mac, use `shasum -a 256` followed by a space, then drag the original ZIP into Terminal and press Return. Stop if the hashes differ.

### Upgrades and testing

Quit Codex first. Replace the Mac app in place or launch the new Windows EXE, reconnect and restart Codex. [Legacy installer scripts](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1) remain available.

[Windows test log](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317) · [All platform checks](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

Cloud checks cover the actual package, masked credentials, a simulated rejected code and retry, temporary OS vault operations and cleanup, cancelling the send dialog and MCP handshakes in both modes. Tests use synthetic mail and no live delivery. Download reputation and managed-device policies can differ.

## Build from source

These commands are for contributors. End users can download the desktop app directly. Use a fresh Python 3.12 environment on the target platform.

```sh
python -m pip install -r requirements-build.txt
python -I -B test_mail.py
python -I -B package_desktop.py
python -I -B test_desktop.py
```

[Report an issue](https://github.com/terry71666/163-mail-codex/issues) · Independent community project. Unaffiliated with NetEase or OpenAI. Redact personal details and credentials before reporting issues.
