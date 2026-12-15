**在 Codex 里，像读 Gmail 一样直接读 163 邮箱。**

用自然语言找邮件、看原文、起草回复。无需转发到 Gmail，也不用复制邮件正文。

[下载 Windows 版 · 24.4 MiB](https://github.com/terry71666/163-mail-codex/releases/download/v2.0.0-beta.1/Mail163-Windows-x64.exe) · [图文教程](https://terry71666.github.io/163-mail-codex/) · [Windows 测试记录](https://github.com/terry71666/163-mail-codex/actions/runs/49622330792/job/152820716317)

1. 登录支持本地 MCP 的 Codex，下载并双击 Windows x64 版。无需安装 Python 或另填 API 密钥。
2. 在本机填写完整的 `@163.com` 邮箱和客户端授权码，点「验证并连接」。点「如何获取？」查看授权码指引。请勿填写登录密码或把授权码发到聊天里。
3. 重启 Codex，新建本地对话，试试「帮我找一下 163 邮箱里那封面试邀请，把原文给我看看」。

默认只读。选「读写与发信」后，每封邮件发送前都由你确认。标记和移动会直接生效。授权码保存在 Windows 凭据管理器中，查询结果会进入 Codex 对话。读写模式的草稿和附件在本机明文保存。

本版暂无 Windows 发布者签名，首次打开可能遇到安全提示。请先核对来源和 SHA-256，保留系统安全保护。云端使用模拟邮件验证了绑定窗口、凭据库、取消发送及两种权限下的工具连接，未登录真实邮箱或投递邮件。

本次只发布 Windows 桌面版。[旧版 Mac 和 Windows 脚本仍可下载，需要 Python](https://github.com/terry71666/163-mail-codex/releases/tag/v1.1.0-beta.1)。

---

**Read 163 Mail in Codex just like Gmail.** Find messages, read the original and draft replies in one chat. [English guide](https://terry71666.github.io/163-mail-codex/#en)

Open the Windows x64 EXE, select English and connect with your 163 address and NetEase app password. Restart Codex and open a local chat. No separate Python installation or API key required.

Start in read-only mode. Manage & send requires confirmation for each send. Flags and moves take effect immediately.

Windows Credential Manager stores the app password. Results enter Codex chats. Drafts and attachments in full mode are stored locally in plain text. The EXE is unsigned. Verify the source and hash, and keep system protections on. Cloud checks used synthetic mail without live delivery.

**SHA-256** · `Mail163-Windows-x64.exe`

`7c30aadfc8a5865c28da7983a48cc73d73c9ca6cb8fc3b0a064e4cf6781dcdf0`
