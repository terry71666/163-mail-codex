**把网易 163 邮箱接入本机 Codex，先查邮件、找截止时间，需要时再确认发信。** 这次提供 Windows x64 单文件版，内置运行环境。无需安装 Python，无需另外填写 OpenAI API 密钥。

[下载 Windows EXE · 24.4 MiB](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe)　·　[图文指南](https://terry71666.github.io/163-mail-codex/)　·　[Windows 云测记录](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317)

1. 登录支持本地 MCP 的 Codex，下载并双击 `Mail163-Windows-x64.exe`。
2. 在本机窗口填写完整的 `@163.com` 地址和网易客户端授权码。点「如何获取？」查看步骤。请勿填写邮箱登录密码，或在聊天里粘贴授权码。
3. 默认「只读」。选择「读写与发信」后可整理邮件和发送回复。点击「验证并连接」，验证时不会发信。
4. 完全退出并重启 Codex，新建本地对话，试试「请用 mail163 列出我的邮箱文件夹，只显示名称」。

发信前会弹窗核对内容，标记和移动会直接生效。授权码存入 Windows 凭据管理器。查询结果会进入 Codex，读写模式的草稿和附件明文保存在本机。

本版暂无 Windows 发布者签名，首次打开可能遇到安全提示。请先核对来源和 SHA-256，保留系统安全保护。云端使用模拟邮件验证了绑定窗口、凭据库、取消发送及两种权限下的工具连接，未登录真实邮箱或投递邮件。

本次只发布 Windows 桌面版。[旧版 Mac 和 Windows 脚本仍可下载，需要 Python](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1)。

---

**Connect NetEase 163 Mail to Codex on Windows x64.** Download the EXE, open it and select English. No separate Python installation or OpenAI API key required. [English guide](https://terry71666.github.io/163-mail-codex/#en)

Enter your address and the NetEase app password in the local window. Start with Read only, or opt into Manage & send. Verify, restart Codex and open a local chat. Each send requires a local review. Flags and moves take effect directly.

Windows Credential Manager stores the app password. Results enter Codex chats. Drafts and attachments in full mode are stored locally in plain text. The EXE is unsigned. Verify the source and hash, and keep system protections on. Cloud checks used synthetic mail without live delivery.

**SHA-256** · `Mail163-Windows-x64.exe`

`7c30aadfc8a5865c28da7983a48cc73d73c9ca6cb8fc3b0a064e4cf6781dcdf0`
