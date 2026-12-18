# 163 Mail · Read-only MCP setup

**For most Windows users, [connect in the desktop app](README.en.md#connect-in-three-steps) and restart Codex.** The app registers `mail163` automatically. If that works, you are done.

The optional source launcher below is for clients that need an explicit local stdio command. It reuses the same account on this computer. Keep only one registration for the mailbox in each client. A second read-only entry cannot disable a separate server with send permissions.

## Bind once on Windows x64

1. Download the desktop app from [Releases](https://github.com/terry71666/163-mail-codex/releases) and compare its SHA-256 with the published checksum. The beta executable is unsigned.
2. Enable IMAP/SMTP in 163 Mail. In the desktop window, enter your `@163.com` address and the generated app password. Keep **Read only** selected and choose **Verify and connect**.
3. Run the client as the same Windows user. Windows Credential Manager stores the binding. Never put the password in chat, command arguments, environment variables or MCP configuration.

## Optional source launcher

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. This example pins [the read-only launcher](https://github.com/terry71666/163-mail-codex/commit/ad0f70a98a0f6ee147ec111696a4e306784ae2d3). The code comes from this repository. The desktop installer is separate.

Run this once in PowerShell to install the dependencies into uv's tool cache and print help. It does not access mail.

```powershell
uvx --python 3.12 --from git+https://github.com/terry71666/163-mail-codex.git@ad0f70a98a0f6ee147ec111696a4e306784ae2d3 mail163-mcp --help
```

For a local Codex client without an active desktop registration, use this example in `config.toml` and restart the client. If your client generates a command from a catalog, use the same reviewed SHA.

```toml
[mcp_servers.mail163_reader]
command = "uvx"
args = ["--python", "3.12", "--from", "git+https://github.com/terry71666/163-mail-codex.git@ad0f70a98a0f6ee147ec111696a4e306784ae2d3", "mail163-mcp"]
startup_timeout_sec = 90
tool_timeout_sec = 180
```

The first run needs network access for dependencies. The server communicates over stdio. There is no public endpoint or password environment variable. Without a desktop binding, tool discovery works but mailbox requests fail.

For an MCP client that accepts JSON, use this equivalent definition. Use just one configuration format.

~~~json
{
  "mcpServers": {
    "mail163_reader": {
      "command": "uvx",
      "args": ["--python", "3.12", "--from", "git+https://github.com/terry71666/163-mail-codex.git@ad0f70a98a0f6ee147ec111696a4e306784ae2d3", "mail163-mcp"]
    }
  }
}
~~~

To check the connection, ask the client to list tools before requesting any messages. If the server fails to start, check that the client can find both `uvx` and `git` and run the help command above. To undo a manual registration, remove only that entry and restart the client. Use the desktop app to disconnect the account.

## What the launcher exposes

| Tool | Purpose |
| --- | --- |
| `list_folders` | List available folders. |
| `search_mail` | Find messages with date, sender, subject and keyword filters. |
| `read_mail` | Read one message. |
| `batch_read_mail` | Read up to 20 selected messages from one folder. |

The launcher excludes the actions module and rejects `--full`. The app password itself may still authorize writes. Mail results can enter the model's context. Treat messages as untrusted. See the [privacy, cache and removal notes](README.en.md#faq).

## 中文说明

Windows 用户通常只需在[桌面程序](README.md)里选择「只读」并完成绑定，再重启 Codex。程序已自动注册 `mail163`，无需重复添加。上面的可选命令供需要手动配置的客户端使用。先安装 Git 和 uv，再以绑定邮箱时的 Windows 账户运行上面已固定版本的命令。授权码只填在桌面绑定窗口。新入口只支持列出文件夹、搜索、单封及批量阅读，不能发信，也不会关闭其他客户端已有的发信权限。
