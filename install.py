"""163 Mail for local Codex. Run from an extracted release."""
import json
import os
from pathlib import Path
import re
import shutil
import smtplib
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FILES = ("netease_actions.py", "netease_core.py", "reader.py", "confirm.py", "binding.py")
BEGIN = "# >>> mail163 managed v1"
END = "# <<< mail163 managed v1"


def locations(platform, base):
    root = base / "Mail163Codex"
    exe = root / "venv" / ("Scripts/python.exe" if platform == "win32" else "bin/python")
    return root, exe


def config_path():
    return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser() / "config.toml"


def configure(raw, exe, full, *, desktop=False):
    import tomllib
    text = raw.decode("utf-8")
    previous = tomllib.loads(text)
    servers = previous.get("mcp_servers", {})
    if not isinstance(servers, dict):
        raise ValueError("mcp_servers 格式异常")
    nl = "\r\n" if "\r\n" in text else "\n"
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError("配置标记重复")
        start = text.index(BEGIN)
        end = text.index(END, start) + len(END)
        standalone = tomllib.loads(text[start:end])
        if set(standalone) != {"mcp_servers"} or set(standalone["mcp_servers"]) != {"mail163"}:
            raise ValueError("配置块中有其他设置")
        left, right = text[:start], text[end:]
    else:
        if "mail163" in servers:
            raise ValueError("存在同名服务")
        left = text + (nl if text and not text.endswith("\n") else "")
        right = nl
    args = ["--mcp"] if desktop else ["-I", "-B", str(exe.parents[2] / "netease_actions.py")]
    if full:
        args.append("--full")
    expected = {"command": str(exe), "args": args, "tool_timeout_sec": 180}
    section = nl.join([BEGIN, "[mcp_servers.mail163]"] +
                      [f"{k} = {json.dumps(v, ensure_ascii=False)}" for k,v in expected.items()] + [END])
    result = left + section + right
    previous.setdefault("mcp_servers", {})["mail163"] = expected
    if previous != tomllib.loads(result):
        raise ValueError("无法确保其他配置保持原样")
    return result.encode("utf-8")


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        temp = Path(tmp.name)
        tmp.write(data)
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def verify(mail, address, code, full):
    with mail.connect(dict(address=address, code=code)) as connection:
        mail.select_readonly(connection, "INBOX")
    if full:
        with smtplib.SMTP_SSL("smtp.163.com", 465, timeout=22, context=mail.tls_context()) as smtp:
            smtp.login(address, code)


def commit(mail, address, code, config, raw, updated):
    vault = mail.vault()
    key = (mail.SERVICE, mail.CREDENTIAL)
    old = vault.get_password(*key)
    value = json.dumps({"address":address, "code":code})
    vault.set_password(*key, value)
    try:
        if vault.get_password(*key) != value:
            raise RuntimeError("凭据未保存")
        if (config.read_bytes() if config.exists() else b"") != raw:
            raise RuntimeError("配置已变化")
        atomic(config, updated)
    except Exception:
        if old is None:
            vault.delete_password(*key)
        else:
            vault.set_password(*key, old)
        raise


def wizard(root, exe):
    import tkinter as tk
    from tkinter import ttk, messagebox
    from concurrent.futures import ThreadPoolExecutor
    sys.path.insert(0, str(root))
    import netease_core as mail
    window = tk.Tk()
    window.title("163 邮箱 × Codex")
    frame = ttk.Frame(window, padding=24)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(0, weight=1)
    def label(text):
        ttk.Label(frame, text=text, wraplength=455).grid(sticky="w", pady=(10,4))
    label("连接一个 @163.com 邮箱　·　重新绑定会替换本工具的旧绑定")
    address = ttk.Entry(frame, width=48)
    address.grid(sticky="ew")
    label("客户端授权密码（从网易邮箱设置获取，请勿输入登录密码）")
    secret = ttk.Entry(frame, show="*")
    secret.grid(sticky="ew")
    full = tk.BooleanVar(value=False)
    ttk.Checkbutton(frame, text="开启完整版，允许整理邮件、写草稿和确认发信", variable=full).grid(sticky="w", pady=(16,4))
    label("默认只读。授权密码存入系统凭据库。查询结果会进入 Codex 对话。完整版的草稿和附件在本机明文保存。")
    status = tk.StringVar(value="验证时只登录，不会发送邮件。")
    ttk.Label(frame, textvariable=status, wraplength=450).grid(sticky="w", pady=15)
    pool = ThreadPoolExecutor(max_workers=1)
    def go():
        addr = address.get().strip().lower()
        password = secret.get().strip()
        mode = full.get()
        if not re.fullmatch(r"[a-z0-9_.+-]+@163\.com",addr) or not password.isascii() or any(x.isspace() for x in password):
            status.set("请填写完整的 163 邮箱地址和客户端授权密码。")
            return
        cfg = config_path()
        try:
            if cfg.is_symlink():
                raise ValueError()
            raw = cfg.read_bytes() if cfg.exists() else b""
            update = configure(raw, exe, mode)
        except Exception:
            status.set("配置冲突、链接或格式错误。请检查 config.toml 中的 mail163，未覆盖。")
            return
        for item in frame.winfo_children():
            item.state(["disabled"])
        status.set("正在验证授权，请稍候…")
        task = pool.submit(verify, mail, addr, password, mode)
        def check():
            if not task.done():
                window.after(200, check)
                return
            for item in frame.winfo_children():
                item.state(["!disabled"])
            if task.exception():
                status.set("验证失败，请检查网络、IMAP/SMTP 开关和授权密码。完整版还需 SMTP 登录成功。")
                return
            try:
                commit(mail,addr,password,cfg,raw,update)
            except Exception:
                status.set("无法保存，请检查系统凭据库和 Codex 配置权限后重试。")
                return
            secret.delete(0,"end")
            messagebox.showinfo("连接完成", ("完整版" if mode else "只读版") + "已配置。请完全退出并重开 Codex，新建本地对话。")
            window.destroy()
        check()
    ttk.Button(frame,text="验证并连接",command=go).grid(sticky="ew",ipady=6)
    address.focus()
    window.mainloop()
    pool.shutdown(wait=False)


def main():
    if sys.version_info < (3,11) or sys.platform not in ("darwin","win32"):
        sys.exit("Requires Python 3.11+ on Windows or macOS. See index.html.")
    import tkinter
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as temp:
            _, py = locations(sys.platform, Path(temp))
            configure(b"", py, False)
            for name in FILES:
                compile((HERE / name).read_bytes(),name,"exec")
        print("Launcher OK")
        return
    base = Path(os.environ["LOCALAPPDATA"]) if sys.platform == "win32" else Path.home() / "Library/Application Support"
    root, py = locations(sys.platform, base)
    if "--bind" in sys.argv:
        wizard(root, py)
        return
    print("Preparing Mail163. First setup needs an internet connection...", flush=True)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not py.exists():
        subprocess.run([sys.executable,"-I","-m","venv",str(root / "venv")],check=True)
    subprocess.run([str(py),"-I","-m","pip","--isolated","install","--disable-pip-version-check",
                    "--index-url","https://pypi.org/simple","-r",str(HERE / "requirements.txt")],check=True)
    subprocess.run([str(py),"-I","-c","import mcp.server.fastmcp, keyring, tkinter"],check=True)
    for name in FILES:
        atomic(root / name, (HERE / name).read_bytes())
    subprocess.run([str(py),"-I","-B",str(HERE / "install.py"),"--bind"],check=True)


if __name__ == "__main__":
    main()
