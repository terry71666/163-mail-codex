from __future__ import annotations

import base64
import imaplib
import json
import re
import ssl
import sys
from contextlib import contextmanager
from datetime import date, timedelta
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from typing import Any

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MAX_SEARCH_READ = 131072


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
    with imaplib.IMAP4_SSL("imap.163.com",993,ssl_context=ssl.create_default_context(),timeout=22) as client:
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
    from mcp.types import ToolAnnotations

    def open_mailbox():
        return connect(load_binding())

    readonly = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)

    @server.tool(annotations=readonly, structured_output=True)
    def list_folders() -> dict[str, Any]:
        """List readable mailbox folders. The default search folder is INBOX."""
        with open_mailbox() as client:
            return {"folders": list(folders_for(client))}

    @server.tool(annotations=readonly, structured_output=True)
    def search_mail(
        folder: str = "INBOX",
        since: date | None = None,
        until: date | None = None,
        sender: str = "",
        subject: str = "",
        keyword: str = "",
        include_body: bool = False,
        limit: int = 15,
        scan_limit: int = 150,
    ) -> dict[str, Any]:
        """Search one folder by dates, sender, subject and keyword. Dates are YYYY-MM-DD and
        inclusive. With neither date it searches the last 90 days. Sender and subject are
        case-insensitive substrings. Keyword matches sender, subject and recipient, and also
        the message body when include_body=true. Large searches may be partial. Returns UIDs
        to use with read_mail. Narrow dates or try another folder if necessary."""
        if since is None and until is None:
            since = date.today() - timedelta(days=89)
        if since and until and since > until:
            raise ValueError("起始日期不能晚于结束日期。")
        if until == date.max:
            raise ValueError("结束日期超出支持范围。")
        if not 1 <= limit <= 50 or not 1 <= scan_limit <= 500:
            raise ValueError("limit 应为 1–50，scan_limit 应为 1–500。")
        client_scan_limit = min(scan_limit, 50) if include_body and keyword.strip() else scan_limit
        sender, subject, keyword = (value.strip().casefold() for value in (sender, subject, keyword))
        criteria = []
        if since:
            criteria += ["SINCE", date_atom(since)]
        if until:
            criteria += ["BEFORE", date_atom(until + timedelta(days=1))]

        with open_mailbox() as client:
            select_readonly(client, folder)
            data = imap_result(client.uid("SEARCH", None, *criteria))
            all_uids = sorted((int(uid) for uid in (data[0] or b"").split()), reverse=True)
            uids = all_uids[:client_scan_limit]
            results = []
            scanned = 0
            partial_bodies = 0
            for offset in range(0, len(uids), 20):
                batch = uids[offset:offset + 20]
                heads = fetch_items(client, batch, "(UID BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE)])")
                for uid in batch:
                    if len(results) >= limit:
                        break
                    if uid not in heads:
                        continue
                    scanned += 1
                    fields = metadata(parse_email(heads[uid][1]))
                    if sender not in fields["from"].casefold() or subject not in fields["subject"].casefold():
                        continue
                    haystack = " ".join(fields[key] for key in ("from", "to", "subject")).casefold()
                    if keyword and keyword not in haystack:
                        if not include_body:
                            continue
                        body_item = fetch_items(
                            client, [uid], f"(UID RFC822.SIZE BODY.PEEK[]<0.{MAX_SEARCH_READ}>)"
                        ).get(uid)
                        if body_item is None:
                            continue
                        size = re.search(rb"\bRFC822.SIZE (\d+)\b", body_item[0])
                        if len(body_item[1]) >= MAX_SEARCH_READ or (
                            size and int(size[1]) > len(body_item[1])
                        ):
                            partial_bodies += 1
                        if keyword not in body_text(parse_email(body_item[1])).casefold():
                            continue
                    results.append({"uid": uid, **fields})
                if len(results) >= limit:
                    break
        return {
            "folder": folder,
            "since": since.isoformat() if since else None,
            "until": until.isoformat() if until else None,
            "messages_in_date_range": len(all_uids),
            "scanned": scanned,
            "partial_search": scanned < len(all_uids) or partial_bodies > 0,
            "partially_read_for_keyword": partial_bodies,
            "messages": results,
        }

    @server.tool(annotations=readonly, structured_output=True)
    def read_mail(uid: int, folder: str = "INBOX") -> dict[str, Any]:
        """Read a specific email by UID and folder from search_mail. Returns header and
        plain-text body only. Attachment contents and external resources are excluded."""
        if not 1 <= uid <= 4_294_967_295:
            raise ValueError("UID 无效，请使用 search_mail 返回的数字。")
        with open_mailbox() as client:
            select_readonly(client, folder)
            item = fetch_items(client, [uid], f"(UID RFC822.SIZE BODY.PEEK[]<0.{MAX_READ}>)").get(uid)
        if item is None:
            raise ValueError("未找到这封邮件。请确认文件夹，或重新搜索获取 UID。")
        info, raw = item
        size = re.search(rb"\bRFC822.SIZE (\d+)\b", info)
        message = parse_email(raw)
        body = body_text(message)
        return {
            "folder": folder,
            "uid": uid,
            **metadata(message),
            "body": body[:18000],
            "body_may_be_truncated": len(body) > 18000 or len(raw) >= MAX_READ
            or (size is not None and int(size[1]) > len(raw)),
        }
