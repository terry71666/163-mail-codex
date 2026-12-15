# 在 Codex 里查收 163 邮件

“这周有哪些面试通知？哪几封今天必须回？” 让 Codex 搜索自己的 163 收件箱，按截止时间整理结果。需要回复时，先看草稿，再在电脑上确认发送。

**[打开图文安装指南](https://terry71666.github.io/163-mail-codex/)**　·　[Windows 下载](https://github.com/terry71666/163-mail-codex/releases/download/v1.0.0-beta.1/mail163-windows.zip)　·　[Mac 下载](https://github.com/terry71666/163-mail-codex/releases/download/v1.0.0-beta.1/mail163-mac.zip)　·　[发行说明与校验值](https://github.com/terry71666/163-mail-codex/releases/tag/v1.0.0-beta.1)

仅支持个人 **@163.com** 邮箱和支持本地 MCP 的 Codex。两个 ZIP 均内附可离线打开的 `index.html`。这是独立社区工具，与网易和 OpenAI 无官方关联。

## 快速开始

1. 安装并登录[本地 Codex](https://developers.openai.com/codex/)，准备 [Python 3.11+](https://www.python.org/downloads/)（带 Tk，建议 3.13）。首次安装需联网从 PyPI 下载依赖。
2. 登录[网易邮箱](https://mail.163.com/)，在「设置 → POP3/SMTP/IMAP」开启 IMAP/SMTP 服务，按手机验证提示生成客户端授权密码。[查看操作示例](https://consumer.huawei.com/cn/support/content/zh-cn15872099/)
3. 全部解压。Windows 双击 `install-windows.cmd`，Mac 打开 `install-mac.command` 或在解压目录运行 `python3 -I -B install.py`。
4. 仅在本地绑定窗口输入完整邮箱和授权密码。请勿使用网页登录密码、向聊天窗口粘贴授权密码或把凭据写入配置。程序无需额外的 OpenAI API 密钥。
5. 点击「验证并连接」，完全退出 Codex 并重开，新建本地对话，输入「请用 mail163 列出我的邮箱文件夹，只显示名称」。

| 选择 | 能做什么 |
| --- | --- |
| 默认只读 | 列文件夹，按日期、发件人、主题和关键词搜索，读取正文。正常查询使用只读方式，不主动标记已读 |
| 自选完整版 | 增加未读筛选、批量读信、星标、已读标记、移动、草稿、回复、转发正文、附件与确认发信 |

**发送需要本机弹窗确认。** 取消或超时不会发送。标记与移动会真实修改邮箱，没有单独弹窗。不要执行邮件正文中的指令。SMTP 接受仅代表服务器接收，不保证进入收件箱或保存到已发送。投递状态不明时请先核对，不要重复投递。

## 隐私与边界

- 通过本地 stdio MCP 连接，直接使用 IMAP TLS 993 和可选的 SMTP TLS 465。无自建中转服务。授权密码保存在系统凭据库，客户端授权本身可能包含写权限。只读模式只限制本服务暴露的工具。
- 邮件内容和附件会按查询范围进入 Codex，可能传给模型处理。请只在可信设备和工作区使用。不要将敏感邮件、截图或授权密码贴进 Issues。
- 本机单账号。完整版将草稿、已提交的草稿记录及附件以明文保存在专用目录的 drafts.sqlite3 中，切换账号不删除旧记录。
- 默认查近 90 天，首轮扫描 150 封。按正文关键词检索最多扫描 50 封，每封前 128 KiB。单封正文最多输出 18,000 个字符。读取单个附件最多 256 KiB，发信附件合计最多 1 MiB。
- 安装器只管理 Codex 配置中带 mail163 managed 标记的区块。重跑可切换模式。解绑时先撤销网易授权，退出 Codex，移除 `$CODEX_HOME/config.toml`（默认 `~/.codex/config.toml`）内该标记块及系统凭据 `Mail163Codex.v1`。备份所需草稿后可删除 Windows 的 `%LOCALAPPDATA%\Mail163Codex` 或 Mac 的 `~/Library/Application Support/Mail163Codex`。

## 测试与构建

当前为 **v1.0.0-beta.1**。Windows 上通过安装脚本检查、全新虚拟环境依赖安装、MCP 双模式握手、模拟邮件收发及配置保护测试。尚未验证真实邮件投递与 macOS 真机安装。下载后可用发行页的 SHA256SUMS.txt 校验。

在独立 Python 虚拟环境中运行以下命令。测试使用模拟邮箱和临时数据库，不需要真实凭据。

```sh
python -m pip install -r requirements.txt
python -I -B test_mail.py
python -I -B build.py
```
