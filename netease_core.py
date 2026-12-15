from __future__ import annotations

import base64
import imaplib
import json
import re
import ssl
import sys
import certifi
from contextlib import contextmanager
from datetime import date, timedelta
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from typing import Any

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def tls_context():
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    return context


def vault():
    if sys.platform == "win32":
        from keyring.backends.Windows import WinVaultKeyring
        return WinVaultKeyring()
    if sys.platform == "darwin":
        from keyring.backends.macOS import Keyring
        return Keyring()
    raise RuntimeError("需要 Windows 凭据管理器或 macOS 钥匙串。")



SERVICE = "Mail163Codex.v1"
CREDENTIAL = "mailbox"
MAX_READ = 1048576
UID_PATTERN = re.compile(rb"\bUID (\d+)\b")
FOLDER_PATTERN = re.compile(rb'^\(([^)]*)\) (?:NIL|"[^"]*") (.+)$')


def load_binding():
    data = vault().get_password(SERVICE, CREDENTIAL)
    if not data:
        raise ValueError("请先在本机绑定网易 163 邮箱。")
    b = json.loads(data)
    if not re.fullmatch(r"[a-zA-Z0-9_.+-]+@163\.com", b["address"]):
        raise ValueError("该扩展仅可操作网易 163 邮箱。")
    return dict(address=b["address"], login=b["address"], code=b["code"])


@contextmanager
def connect(binding):
    with imaplib.IMAP4_SSL("imap.163.com",993,ssl_context=tls_context(),timeout=22) as client:
        try:
            client.login(binding["address"],binding["code"])
            if "ID" in client.capabilities:
                imap_result(client.xatom("ID",'("name" "Codex Mail Actions" "version" "1.0")'))
        except imaplib.IMAP4.error:
            raise ValueError("网易登录失败，请核对客户端授权。") from None
        yield client


def imap_result(result):
    status, data = result
    if status != "OK":
        raise ValueError("网易邮件服务器未能完成此查询。请稍后重试或缩小查询范围。")
    return data


def decode_folder(name: bytes) -> str:
    def decode(match: re.Match[bytes]) -> bytes:
        value = match[1]
        if not value:
            return b"&"
        value = value.replace(b",", b"/")
        return base64.b64decode(value + b"=" * (-len(value) % 4)).decode("utf-16be").encode()
    return re.sub(rb"&([A-Za-z0-9+,]*)-", decode, name).decode("utf-8", "replace")


def folders_for(client) -> dict[str, str]:
    folders = {"INBOX": "INBOX"}
    for line in imap_result(client.list()):
        if not isinstance(line, bytes):
            continue
        parsed = FOLDER_PATTERN.fullmatch(line)
        if not parsed or b"\\noselect" in parsed[1].lower():
            continue
        try:
            token = parsed[2]
            if token.startswith(b'"') and token.endswith(b'"'):
                name = re.sub(rb'\\(["\\])', rb'\1', token[1:-1])
            else:
                name = token
            if not name or any(c < 32 or c >= 127 for c in name) or name.upper() == b"INBOX":
                continue
            escaped = name.replace(b"\\", b"\\\\").replace(b'"', b'\\"')
            folders.setdefault(decode_folder(name), '"' + escaped.decode("ascii") + '"')
        except (ValueError, UnicodeError):
            continue
    return folders


def select_readonly(client, folder: str) -> None:
    token = "INBOX" if folder.upper() == "INBOX" else folders_for(client).get(folder)
    if token is None:
        raise ValueError("找不到这个文件夹。请使用 list_folders 返回的名称。")
    imap_result(client.select(token, readonly=True))


def date_atom(day: date) -> str:
    return f"{day.day:02d}-{MONTHS[day.month - 1]}-{day.year}"


def fetch_items(client, uids: list[int], query: str) -> dict[int, tuple[bytes, bytes]]:
    if not uids:
        return {}
    items = imap_result(client.uid("FETCH", ",".join(map(str, uids)), query))
    matches = {}
    for item in items:
        if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], bytes):
            info, value = item
            match = UID_PATTERN.search(info)
            if match:
                matches[int(match[1])] = (info, value)
    return matches


def metadata(message) -> dict[str, str]:
    return {field.lower(): str(message[field] or "")[:1500] for field in ("Subject", "From", "To", "Date")}


class TextFromHTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head"}:
            self.skip += 1
        if tag in {"p", "div", "li", "br", "tr", "blockquote"} and not self.skip:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head"}:
            self.skip = max(0, self.skip - 1)

    def handle_data(self, value):
        if not self.skip:
            self.parts.append(value)


def body_text(message) -> str:
    part = message.get_body(preferencelist=("plain", "html"))
    if part is None or part.get_content_disposition() == "attachment":
        return ""
    try:
        if part.get_content_charset() in ("gb2312", "gbk", "x-gbk"):
            value = (part.get_payload(decode=True) or b"").decode("gb18030", "replace")
        else:
            value = part.get_content(errors="replace")
    except (LookupError, ValueError):
        value = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
    if not isinstance(value, str):
        return ""
    if part.get_content_type() == "text/html":
        converter = TextFromHTML()
        converter.feed(value)
        value = "".join(converter.parts)
    return re.sub(r"\n[ \t]*\n(?:[ \t]*\n)*", "\n\n", value).strip()


def parse_email(raw: bytes):
    return BytesParser(policy=policy.default).parsebytes(raw)


def register_reader(server):
    from reader import register_reader as attach
    attach(server)
