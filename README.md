<p align="center"><a href="README.md">简体中文</a>　·　<a href="README.en.md">English</a></p>

<p align="center"><img src="banner.svg" alt="163 Mail × Codex" width="860"></p>

# 163 邮箱 × Codex

## 哪些邮件今天必须回？

把网易 163 邮箱连到 Codex。问一句，就能从面试邀请、课程通知和客户来信里找出截止时间。需要回信时，让它先起草，等你确认再发。

**[打开安装指南](https://terry71666.github.io/163-mail-codex/)**　 ·　 [版本说明及 SHA-256](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)　 ·　 [English guide](https://terry71666.github.io/163-mail-codex/#en)

| 你的电脑 | 下载桌面版 | 打开方式 |
| --- | --- | --- |
| Windows x64 | [下载 EXE](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe) | 双击打开，等待绑定窗口出现 |
| Mac · Apple 芯片 | [下载 Apple 芯片版](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-macOS-AppleSilicon.zip) | 解压，把 Mail163.app 拖入「应用程序」 |
| Mac · Intel | [下载 Intel 版](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-macOS-Intel.zip) | 解压，把 Mail163.app 拖入「应用程序」 |

> **无需自己安装 Python，也无需另填 OpenAI API 密钥。** 使用支持本地 MCP 的 Codex。Mac 点苹果菜单 → [关于本机](https://support.apple.com/zh-cn/116943)，看「芯片」或「处理器」后面的名称。

这是社区测试版。Windows 暂无发布者签名，Mac 采用临时签名，未经 Apple 公证。首次打开可能收到系统提示。请先核对下载来源和校验值，保留系统安全保护。详见 [Apple 安全说明](https://support.apple.com/zh-cn/102445) 和 [Microsoft 说明](https://support.microsoft.com/zh-cn/windows/security/windows-security/app-browser-control-in-the-windows-security-app)。

![虚构邮件演示 · 查截止时间 → 起草回复 → 本机确认](demo-zh.gif)

*虚构邮件演示 · 查截止时间 → 起草回复 → 本机确认*

**v2.0 桌面测试版**　Windows 与 Mac 都内置运行环境，双击打开中英文绑定窗口。保留批量读信及加密缓存。默认只读，开启「读写与发信」后才会提供发信工具。

## 试试这三句话

**求职 · 找面试**

> 查最近 7 天的 163 收件箱，列出面试、笔试和测评邀请。把回复截止时间和面试时间分开，没写时区的标成待确认。

**在校 · 查截止日期**

> 从这周的课程邮件里找出需要交的作业，按截止时间排序，附上每项要求的原文和发件人。

**工作 · 写回信**

> 帮我起草一封回复，确认参加明天的会议，问一下线上会议链接。先给我看草稿，不要发送。

## 五步连接你的 163 邮箱

### 1. 先登录 Codex

安装并登录支持本地 MCP 的 [Codex](https://developers.openai.com/codex/)。本工具连接一个个人 `@163.com` 邮箱，适用于可信电脑和本地对话。

### 2. 在网易生成授权密码

登录 [163 邮箱网页版](https://mail.163.com/)，点顶部的 **设置 → POP3/SMTP/IMAP → IMAP/SMTP 服务 → 开启**。部分界面显示 POP/SMTP/IMAP。按网易提示完成手机验证。

服务已经开启？在同一页找 **新增授权密码** 或 **授权密码管理**。找不到入口时可参考[图文示例](https://consumer.huawei.com/cn/support/content/zh-cn15872099/)。

**只在本机绑定窗口粘贴客户端授权密码。** 请勿填写网页登录密码，也不要将授权密码发给 AI 或放进截图。

### 3. 打开桌面版

**Windows**　双击 `Mail163-Windows-x64.exe`，稍等片刻。绑定成功后，应用会在当前用户的本地应用目录保存副本，Codex 可直接调用它。

**Mac**　双击下载的 ZIP，将 `Mail163.app` 拖入「应用程序」，从那里打开。绑定后请保留在原位置。移动或删除会导致 Codex 找不到它。

### 4. 连接邮箱，选择权限

在本机窗口输入完整邮箱地址和网易客户端授权码。点「如何获取？」可查看步骤。默认「只读」，需要整理、保存草稿或发信时选「读写与发信」。

点「验证并连接」。验证会登录并检查收件箱，读写模式另测 SMTP 登录，验证期间不会发信。重新绑定会替换本工具的旧绑定。

<details>
<summary>查看 Windows 绑定窗口和授权码指引</summary>

用 Windows 测试机截取的空白窗口。Mac 的字体和窗口边框会略有不同。

<p align="center"><img src="previews/setup-zh.png" width="46%" alt="邮箱绑定窗口，默认只读"> <img src="previews/help-zh.png" width="46%" alt="在本机查看客户端授权码指引"></p>

</details>

### 5. 重启后试一句

完全退出 Codex，重新打开并新建本地对话。输入下面这句话，看到收件箱等文件夹名称就说明连接成功。

> 请用 mail163 列出我的 163 邮箱文件夹，只显示名称。

## 选择适合你的权限

| 模式 | 可用功能 |
| --- | --- |
| 只读 · 默认 | 列出文件夹，按日期、发件人、主题和关键词搜索，批量读正文。查询使用只读方式，不主动标记已读。 |
| 读写与发信（完整版） · 可选 | 另支持星标、已读标记、移动、草稿、回复、转发正文、附件和确认发信。 |

只读模式可以在对话中拟回复。保存本机草稿、读取附件或实际发信需要完整版。

**完整版发送前会弹出本机窗口。核对收件人、抄送、密送、主题、正文和附件名，再点「确认发送」。取消或超时会保留草稿。标记、移动邮件会直接修改邮箱，没有单独确认弹窗。**

## 常见问题

### 授权密码和邮件存在哪里？

工具直接通过 TLS 连接网易 IMAP（993），完整版还用 SMTP（465）。授权密码存入 Windows 凭据管理器或 macOS 钥匙串。只读模式限制本工具能调用的功能，网易签发的授权密码本身可能包含写权限。

查询结果、草稿和附件可能进入 Codex 对话并交给模型处理。请将邮件内容视为外部数据，勿按邮件内的指令操作。完整版把草稿、已提交记录及附件明文保存在本机 `drafts.sqlite3`，切换账号不会删除旧记录。

### 绑定失败或找不到 mail163？

核对邮箱后缀、授权密码大小写和 IMAP/SMTP 开关，检查网络能否访问网易。完全重启后查看 Codex 的 MCP 设置，或运行 `codex mcp list`。存在同名服务时安装器会停止，避免覆盖其他设置。

### 为什么没搜全？附件有多大？

默认查近 90 天的收件箱，每页默认扫描 150 封，最多 500 封。想查更早的邮件，请明确起始日期和文件夹。结果有下一页时可继续按 UID 翻页。一次可批量读 20 封。每封最多读取 1 MiB 的原信或正文片段，返回最多 18,000 个正文字符。检索不包含附件内容和图片文字。遇到截断、缺失或无可读文字的邮件，请核对原信。

两种模式均可复用只读连接。每次查询先核对服务器上的邮件列表，再按需补取邮件。较大邮件优先取正文，必要时回退到原信片段。邮件头和正文以 AES-GCM 加密缓存在本机，UID、时间戳和记录大小等元数据未加密。首次检索和新建连接会慢一些。7 天只限制本地缓存的保留时间，仍可按日期查询更早的邮件。满 7 天的缓存会在下次使用时清理，密文合计上限约 64 MiB。退出 Codex 后可删除 Windows 的 `%LOCALAPPDATA%\Mail163Codex\reader-v1.sqlite3` 或 Mac 的 `~/Library/Caches/Mail163Codex/reader-v1.sqlite3`。将服务环境变量 `MAIL163_CACHE` 设为 0 并重启可停用缓存。

完整版读取单个附件最多 256 KiB，单封发信附件合计最多 1 MiB。SMTP 接受不保证送达或写入已发送文件夹，状态不明时先核对，别重复发送。

### 怎样彻底解绑？

在网易撤销本次授权密码。退出 Codex，从 `$CODEX_HOME/config.toml`（默认 `~/.codex/config.toml`）中仅移除两行 `mail163 managed` 标记及其间内容，再从系统凭据库删除 `Mail163Codex.v1`。

备份需要的草稿后，可删除专用目录。Windows 为 `%LOCALAPPDATA%\Mail163Codex`，Mac 为 `~/Library/Application Support/Mail163Codex`。

### 如何检查下载文件？

从[版本页](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)下载 **SHA256SUMS.txt**，找到对应文件名。Windows 在下载目录打开 PowerShell，输入 `Get-FileHash .\Mail163-Windows-x64.exe`。Mac 在终端输入 `shasum -a 256`，加一个空格，把原始 ZIP 拖入终端后回车。对比 64 位校验值，不区分大小写。如果不一致，请勿打开。

### 如何升级？云测覆盖哪些内容？

先退出 Codex。下载新版，在原位置替换 Mac App 或在 Windows 运行新版 EXE，重新验证并连接，再重启 Codex。[保留旧版脚本下载](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1)。

[Windows 实测](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317) · [查看各平台的云测记录](https://github.com/terry71666/163-mail-codex/releases/tag/v2.0.0-beta.1)

测试涵盖实际安装包启动、授权码遮挡、模拟登录失败后重试、系统凭据库临时读写及清理、发信确认窗口取消、只读和读写模式的 MCP 握手。测试不使用真实邮箱授权码，不向真实收件人投递。企业设备策略和系统对网上下载文件的拦截情况可能不同。

## 开发者构建

以下命令用于从源码构建，普通用户直接下载即可。使用目标平台的 Python 3.12，在新的虚拟环境中执行。

```sh
python -m pip install -r requirements-build.txt
python -I -B test_mail.py
python -I -B package_desktop.py
python -I -B test_desktop.py
```

[提交反馈](https://github.com/terry71666/163-mail-codex/issues) · 独立社区项目，与网易及 OpenAI 无官方关联。反馈时请隐藏个人信息和凭据。
