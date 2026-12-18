<p align="center"><a href="README.md">简体中文</a>　·　<a href="README.en.md">English</a></p>

# 163 Mail for Codex

**Read 163 Mail in Codex just like Gmail.**

Find a message, read the original and draft a reply in the same chat. No forwarding to Gmail or copying email text.

**[Download for Windows](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe)** · [Setup guide](https://terry71666.github.io/163-mail-codex/#en) · [Release and SHA-256](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

Windows x64 · 24.4 MiB · Read-only by default. You approve each send.

[Read-only MCP configuration](MCP.md) · [TensorBlock profile](https://www.tensorblock.co/mcp/servers/github-terry71666-163-mail-codex-66c7f02d)

Unsigned beta. Check the source and SHA-256 before opening.

> “Find the interview invitation in my 163 inbox.”
>
> “Show me the original and draft a reply.”

![Sample conversation showing how to find, read and reply to 163 Mail in Codex](demo-en.gif)

## Connect in three steps

Sign in to [Codex](https://developers.openai.com/codex/) on a PC with local MCP support. No separate Python installation or OpenAI API key required.

1. **Get an app password.** Sign in to [163 Mail](https://mail.163.com/). Open 设置 (Settings) → POP3/SMTP/IMAP, enable IMAP/SMTP 服务 and complete phone verification. Already enabled? Choose 新增授权密码 or 授权密码管理. [Illustrated guide in Chinese](https://consumer.huawei.com/cn/support/content/zh-cn15872099/)
2. **Connect.** Double-click `Mail163-Windows-x64.exe`, choose **English** and enter your full `@163.com` address and app password. Keep **Read only** and click **Verify and connect**.
3. **Ask a question.** Quit Codex completely, reopen it and start a local chat. Try “Read the latest email in my 163 inbox.”

**Enter the app password only in the desktop window.** Never use your login password or share the app password in chat. Mail results enter your Codex conversation.

<details>
<summary>View setup screenshots</summary>

The screenshot shows the optional Manage &amp; send mode. The default is Read only.

<p align="center"><img src="previews/setup-en.png" width="46%" alt="Setup window showing Manage and send"> <img src="previews/help-en.png" width="46%" alt="App password instructions"></p>

</details>

## Try these prompts

- **Inbox** — Find last month’s train invoice in my 163 inbox.
- **Coursework** — Which assignments are due this week? Quote the line that gives each deadline.
- **Replies** — Confirm Wednesday’s interview and ask for the meeting link. Show me the draft first.

## Sending mail

**Read only** lets you search, read in batches and draft replies in chat without marking messages as read. Choose **Manage & send** during setup to save drafts, read attachments, organise mail or send. Reconnecting replaces the previous account. Verification sends no email.

Review recipients, Cc, Bcc, subject, body and attachment names in the desktop window before clicking **Send**. Cancelling or timing out keeps the draft. **Changes to flags and folders take effect immediately.**

## FAQ

<details>
<summary>Where do my credentials and mail go?</summary>

The tool connects directly to NetEase over TLS via IMAP (993) and, in full mode, SMTP (465). Windows Credential Manager stores your app password. Read-only mode limits the available tools. The password itself may still grant write access.

Results, drafts and attachments can enter the Codex conversation and be processed by the model. Treat messages as untrusted data. Full mode stores drafts, submission records and attachments in plaintext in the local file `drafts.sqlite3`. Switching accounts retains old records.

</details>

<details>
<summary>Setup failed or mail163 is missing?</summary>

Check the domain, app password, IMAP/SMTP switch and connectivity to NetEase. Restart Codex and check MCP settings or run `codex mcp list`. Setup stops if an unrelated service already uses the same name.

</details>

<details>
<summary>What are the search and attachment limits?</summary>

The default inbox search covers 90 days. Each page scans 150 messages by default, up to 500. Specify a start date and folder for older mail. Follow the UID cursor for older pages. Read up to 20 messages together. The reader processes up to 1 MiB per message or selected text section and returns up to 18,000 characters per message. Search excludes attachment contents and text in images. Check the original for missing, partial or unreadable messages.

Both modes reuse a read-only connection and check current message IDs before filling cache gaps. Larger messages prefer the text section with a bounded raw fallback. Headers and text are cached locally using AES-GCM. UIDs, timestamps and record sizes remain visible. Initial searches and reconnects take longer. The seven-day cache limit does not limit the age of searchable mail. The cache holds about 64 MiB and clears expired records on the next use. Quit Codex to remove `%LOCALAPPDATA%\Mail163Codex\reader-v1.sqlite3`. Set `MAIL163_CACHE=0` in the server environment and restart to disable caching.

Full mode reads attachments up to 256 KiB each and sends up to 1 MiB combined per message. SMTP acceptance does not guarantee delivery or a Sent copy. Check uncertain deliveries before retrying.

</details>

<details>
<summary>How do I disconnect?</summary>

Revoke this app password in NetEase. Quit Codex, remove only the two `mail163 managed` markers and the block between them from `$CODEX_HOME/config.toml` (default `~/.codex/config.toml`), then remove `Mail163Codex.v1` from your system credential store.

Back up drafts you need before deleting the dedicated directory. On Windows it is `%LOCALAPPDATA%\Mail163Codex`.

</details>

<details>
<summary>How can I check the download?</summary>

Compare the SHA-256 with the entry for the exact filename in **SHA256SUMS.txt** on the [release page](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1). Windows PowerShell users can run `Get-FileHash .\Mail163-Windows-x64.exe` in Downloads. Stop if the hashes differ. Keep system protections on. See [Microsoft guidance](https://support.microsoft.com/en-us/windows/security/windows-security/app-browser-control-in-the-windows-security-app).

</details>

<details>
<summary>Upgrades and testing</summary>

Quit Codex first. Launch the new Windows EXE, reconnect and restart Codex. [Legacy Mac and Windows scripts (Python required)](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1) remain available.

[Windows test log](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317) · [Release notes and SHA-256](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

Cloud checks cover the actual package, masked credentials, a simulated rejected code and retry, temporary OS vault operations and cleanup, cancelling the send dialog and MCP handshakes in both modes. Tests use synthetic mail and no live delivery. Download reputation and managed-device policies can differ.

</details>

<details>
<summary>Build from source</summary>

These commands are for contributors. End users can download the desktop app directly. This release targets Windows x64. Use a clean 64-bit Python 3.12 environment on Windows.

```sh
python -m pip install -r requirements-build.txt
python -I -B test_mail.py
python -I -B package_desktop.py
python -I -B test_desktop.py
```

</details>

[Report an issue](https://github.com/terry71666/163-mail-codex/issues) · Independent community project. Unaffiliated with NetEase or OpenAI. Redact personal details and credentials before reporting issues.
