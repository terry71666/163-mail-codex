<p align="center"><a href="README.md">简体中文</a>　·　<a href="README.en.md">English</a></p>

# codex读取163邮箱

**在 Codex 里，像读 Gmail 一样直接读 163 邮箱。**

绑定后，在 Codex 对话里用自然语言找邮件、看原文、起草回复。无需转发到 Gmail，也不用复制粘贴。

**[下载 Windows 版](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe)**　·　[图文教程](https://terry71666.github.io/163-mail-codex/)　·　[版本与校验值](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

Windows x64 · 24.4 MiB · 默认只读，发信前由你确认。

[手动配置只读 MCP](MCP.md#中文说明)　·　[TensorBlock 主页](https://www.tensorblock.co/mcp/servers/github-terry71666-163-mail-codex-66c7f02d)

测试版未签名，打开前请核对来源和 SHA-256。

> 「帮我找一下 163 邮箱里那封面试邀请。」
>
> 「把原文给我看看，再帮我起草一封回复。」

![虚构邮件演示 · 在 Codex 中查找 163 邮件、阅读原文并追问](demo-zh.gif)

## 三步绑定邮箱

先在电脑上登录支持本地 MCP 的 [Codex](https://developers.openai.com/codex/)。无需另装 Python 或填写 OpenAI API 密钥。

1. **获取授权码。** 登录 [163 邮箱网页版](https://mail.163.com/)，点「设置」→「POP3/SMTP/IMAP」，开启「IMAP/SMTP 服务」并完成手机验证。已开启的用户在同一页找「新增授权密码」或「授权密码管理」。[查看图文示例](https://consumer.huawei.com/cn/support/content/zh-cn15872099/)
2. **连接邮箱。** 双击 `Mail163-Windows-x64.exe`，填入完整的 `@163.com` 地址和客户端授权码，点「验证并连接」。初次使用建议保留「只读」。
3. **直接提问。** 完全退出 Codex，重新打开并新建本地对话。试试「帮我读一下 163 邮箱里最新的那封邮件」。

**授权码只填在本机绑定窗口。** 请勿填写登录密码或把授权码发给 AI。查询结果会进入 Codex 对话。

<details>
<summary>查看绑定窗口和授权码截图</summary>

<p align="center"><img src="previews/setup-zh.png" width="46%" alt="邮箱绑定窗口，默认只读"> <img src="previews/help-zh.png" width="46%" alt="在本机查看客户端授权码指引"></p>

</details>

## 可以这样问

- **搜邮件**　帮我在 163 邮箱里找上个月那张高铁电子发票。
- **找作业**　这周要交哪些作业？附上写明截止时间的原文。
- **写回信**　帮我确认参加周三的面试，再问一下会议链接。先给我看草稿。

## 需要发信时

默认「只读」可以搜索、批量读信和在对话里拟回复，保留邮件的已读状态。要保存本机草稿、读取附件、整理邮件或发信，请在绑定时选「读写与发信」。重新绑定会替换原账号，验证时不会发信。

发信前，在电脑弹窗核对收件人、抄送、密送、主题、正文和附件名，再点「确认发送」。取消或超时会保留草稿。**标记和移动邮件会直接生效。**

## 常见问题

<details>
<summary>授权密码和邮件存在哪里？</summary>

工具直接通过 TLS 连接网易 IMAP（993），读写与发信模式还用 SMTP（465）。授权密码存入 Windows 凭据管理器。只读模式限制本工具能调用的功能，网易签发的授权密码本身可能包含写权限。

查询结果、草稿和附件可能进入 Codex 对话并交给模型处理。请将邮件内容视为外部数据，勿按邮件内的指令操作。读写与发信模式把草稿、已提交记录及附件明文保存在本机 `drafts.sqlite3`，切换账号不会删除旧记录。

</details>

<details>
<summary>绑定失败或找不到 mail163？</summary>

核对邮箱后缀、授权密码大小写和 IMAP/SMTP 开关，检查网络能否访问网易。完全重启后查看 Codex 的 MCP 设置，或运行 `codex mcp list`。存在同名服务时安装器会停止，避免覆盖其他设置。

</details>

<details>
<summary>为什么没搜全？附件有多大？</summary>

默认查近 90 天的收件箱，每页默认扫描 150 封，最多 500 封。想查更早的邮件，请明确起始日期和文件夹。结果有下一页时可继续按 UID 翻页。一次可批量读 20 封。每封最多读取 1 MiB 的原信或正文片段，返回最多 18,000 个正文字符。检索不包含附件内容和图片文字。遇到截断、缺失或无可读文字的邮件，请核对原信。

两种模式均可复用只读连接。每次查询先核对服务器上的邮件列表，再按需补取邮件。较大邮件优先取正文，必要时回退到原信片段。邮件头和正文以 AES-GCM 加密缓存在本机，UID、时间戳和记录大小等元数据未加密。首次检索和新建连接会慢一些。7 天只限制本地缓存的保留时间，仍可按日期查询更早的邮件。满 7 天的缓存会在下次使用时清理，密文合计上限约 64 MiB。退出 Codex 后可删除 Windows 的 `%LOCALAPPDATA%\Mail163Codex\reader-v1.sqlite3`。将服务环境变量 `MAIL163_CACHE` 设为 0 并重启可停用缓存。

读写与发信模式读取单个附件最多 256 KiB，单封发信附件合计最多 1 MiB。SMTP 接受不保证送达或写入已发送文件夹，状态不明时先核对，别重复发送。

</details>

<details>
<summary>怎样彻底解绑？</summary>

在网易撤销本次授权密码。退出 Codex，从 `$CODEX_HOME/config.toml`（默认 `~/.codex/config.toml`）中仅移除两行 `mail163 managed` 标记及其间内容，再从系统凭据库删除 `Mail163Codex.v1`。

备份需要的草稿后，可删除专用目录。Windows 为 `%LOCALAPPDATA%\Mail163Codex`。

</details>

<details>
<summary>如何检查下载文件？</summary>

从[版本页](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)下载 **SHA256SUMS.txt**，找到对应文件名。Windows 在下载目录打开 PowerShell，输入 `Get-FileHash .\Mail163-Windows-x64.exe`。对比 64 个字符的校验值，不区分大小写。如果不一致，请勿打开。遇到安全警告时请保留系统保护，参考 [Microsoft 说明](https://support.microsoft.com/zh-cn/windows/security/windows-security/app-browser-control-in-the-windows-security-app)。

</details>

<details>
<summary>如何升级？云测覆盖哪些内容？</summary>

先退出 Codex。下载并运行新版 Windows EXE，重新验证并连接，再重启 Codex。[旧版 Mac 和 Windows 脚本（需要 Python）](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1)。

[Windows 实测](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317) · [版本说明与校验值](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

测试涵盖实际安装包启动、授权码遮挡、模拟登录失败后重试、系统凭据库临时读写及清理、发信确认窗口取消、只读和读写模式的 MCP 握手。测试不使用真实邮箱授权码，不向真实收件人投递。企业设备策略和系统对网上下载文件的拦截情况可能不同。

</details>

<details>
<summary>开发者构建</summary>

以下命令用于从源码构建，普通用户直接下载即可。本次只发布 Windows x64。使用 64 位 Windows 和 Python 3.12，在新的虚拟环境中执行。

```sh
python -m pip install -r requirements-build.txt
python -I -B test_mail.py
python -I -B package_desktop.py
python -I -B test_desktop.py
```

</details>

[提交反馈](https://github.com/terry71666/163-mail-codex/issues) · 独立社区项目，与网易及 OpenAI 无官方关联。反馈时请隐藏个人信息和凭据。
