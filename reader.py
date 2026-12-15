"""Bounded, encrypted local text cache. Never authoritative for mailbox membership."""

import atexit
import hashlib
import hmac
import imaplib
import json
import os
import re
import sqlite3
import sys
import threading
import time
from contextlib import closing, suppress
from datetime import date, timedelta
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

import netease_core as mail


def cache_path():
    base = (
        Path(os.environ["LOCALAPPDATA"])
        if sys.platform == "win32"
        else Path.home() / "Library" / "Caches"
    )
    return base / "Mail163Codex" / "reader-v1.sqlite3"


class TextCache:
    def __init__(self, binding, folder, version):
        self.db = None
        if not version or os.environ.get("MAIL163_CACHE") == "0":
            return
        try:
            path = cache_path()
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            if path.is_symlink() or path.parent.is_symlink():
                return
            self.db = sqlite3.connect(path, timeout=0.4)
            self.db.execute("PRAGMA trusted_schema=OFF")
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS salt (id INTEGER PRIMARY KEY, value BLOB)"
            )
            self.db.execute(
                "INSERT OR IGNORE INTO salt VALUES (1,?)", (os.urandom(32),)
            )
            salt = self.db.execute("SELECT value FROM salt WHERE id=1").fetchone()[0]
            # The random app password stays in the OS vault. Never store a derived key.
            secret = json.dumps([binding["address"], binding["code"]]).encode()
            key = hashlib.pbkdf2_hmac("sha256", secret, salt, 200000)
            self.aead = AESGCM(key)
            scope = json.dumps([folder, version]).encode()
            self.scope = hmac.digest(key, scope, "sha256")
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS entries (scope BLOB, uid INTEGER, "
                "stamp INTEGER, payload BLOB, PRIMARY KEY(scope,uid))"
            )
            self.db.execute(
                "DELETE FROM entries WHERE stamp < ?", (int(time.time()) - 604800,)
            )
            self.db.commit()
        except (OSError, sqlite3.Error, KeyError, TypeError, ValueError, OverflowError):
            self.close()

    def close(self):
        if self.db is not None:
            self.db.close()
            self.db = None

    def get(self, uids):
        result = {}
        if self.db is None or not uids:
            return result
        try:
            marks = ",".join("?" for _ in uids)
            sql = f"SELECT uid,payload FROM entries WHERE scope=? AND uid IN ({marks})"
            for uid, blob in self.db.execute(sql, (self.scope, *uids)):
                try:
                    plain = self.aead.decrypt(
                        blob[:12], blob[12:], self.scope + str(uid).encode()
                    )
                    result[uid] = json.loads(plain)
                except (InvalidTag, TypeError, ValueError, OverflowError):
                    continue
        except sqlite3.Error:
            self.close()
        return result

    def put(self, rows):
        if self.db is None or not rows:
            return
        try:
            now = int(time.time())
            with self.db:
                for uid, row in rows.items():
                    nonce = os.urandom(12)
                    plain = json.dumps(row, ensure_ascii=False).encode()
                    blob = nonce + self.aead.encrypt(
                        nonce, plain, self.scope + str(uid).encode()
                    )
                    self.db.execute(
                        "INSERT OR REPLACE INTO entries VALUES (?,?,?,?)",
                        (self.scope, uid, now, blob),
                    )
                # Drop the oldest records first when cached ciphertext exceeds 64 MiB.
                total = (
                    self.db.execute(
                        "SELECT SUM(length(payload)) FROM entries"
                    ).fetchone()[0]
                    or 0
                )
                if total > 64 * 1024**2:
                    for rid, n in self.db.execute(
                        "SELECT rowid,length(payload) FROM entries ORDER BY stamp,rowid"
                    ).fetchall():
                        self.db.execute("DELETE FROM entries WHERE rowid=?", (rid,))
                        total -= n
                        if total <= 60 * 1024**2:
                            break
        except sqlite3.Error:
            self.close()


class Connection:
    """One serialized, read-only IMAP session per server. No retry of writes."""

    def __init__(self):
        self.lock = threading.Lock()
        self.client = self.context = None
        self.used = 0
        self.identity = None

    def reset(self):
        if self.context is not None:
            with suppress(Exception):
                self.context.__exit__(None, None, None)
        self.client = self.context = self.identity = None

    def run(self, fn):
        with self.lock:
            binding = mail.load_binding()
            identity = hashlib.sha256(
                json.dumps(binding, sort_keys=True).encode()
            ).digest()
            for attempt in range(2):
                if identity != self.identity or time.monotonic() - self.used > 90:
                    self.reset()
                try:
                    if self.client is None:
                        cm = mail.connect(binding)
                        self.client = cm.__enter__()
                        self.context, self.identity = cm, identity
                    result = fn(self.client, binding)
                    self.used = time.monotonic()
                    return result
                except (imaplib.IMAP4.abort, OSError, EOFError):
                    self.reset()
                    if attempt:
                        raise ValueError("读取连接中断，请稍后重试。") from None


def batches(items, n):
    for start in range(0, len(items), n):
        yield items[start : start + n]


def choose_part(structure):
    # Parse only IMAP lists, quoted strings and atoms. Skip opaque literals.
    stack = [[]]
    for token in re.findall(rb'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+', structure):
        if token == b"(":
            if len(stack) > 40:
                return None
            child = []
            stack[-1].append(child)
            stack.append(child)
        elif token == b")":
            if len(stack) == 1:
                break
            stack.pop()
        else:
            stack[-1].append(token.strip(b'"').lower())
    if len(stack) != 1 or not stack[0]:
        return None

    def walk(node, path):
        if not isinstance(node, list) or len(node) < 2:
            return
        if any(isinstance(v, list) and v and v[0] == b"attachment" for v in node):
            return
        if isinstance(node[0], list):
            for i, child in enumerate(node):
                if not isinstance(child, list):
                    break
                yield from walk(child, path + [i + 1])
        elif node[0] == b"text" and node[1] in (b"plain", b"html") and len(node) >= 7:
            params = node[2] if isinstance(node[2], list) else []
            charset = next(
                (v for k, v in zip(params[::2], params[1::2]) if k == b"charset"),
                b"utf-8",
            )
            if not re.fullmatch(rb"[a-z0-9._-]{1,64}", charset):
                return
            if node[5] not in (
                b"base64",
                b"quoted-printable",
                b"7bit",
                b"8bit",
                b"binary",
            ):
                return
            yield (
                ".".join(map(str, path or [1])),
                node[1].decode(),
                charset.decode(),
                node[5].decode(),
                int(node[6]),
            )

    try:
        return min(walk(stack[0][0], []), key=lambda p: p[1] != "plain", default=None)
    except (ValueError, TypeError, AttributeError, IndexError):
        return None


def sections(client, uids):
    if not uids:
        return {}
    data = mail.imap_result(
        client.uid("FETCH", ",".join(map(str, uids)), "(UID BODYSTRUCTURE)")
    )
    parts, buf = {}, b""
    for item in data:
        if isinstance(item, tuple):
            buf += re.sub(rb"\{\d+\}$", b'"literal" ', item[0])
            continue
        if not isinstance(item, bytes):
            continue
        line, buf = buf + item, b""
        match = re.search(rb"\bUID (\d+)\b", line)
        if match and b"BODYSTRUCTURE " in line:
            part = choose_part(line.split(b"BODYSTRUCTURE ", 1)[1])
            if part:
                parts[int(match[1])] = part
    return parts


def load_text(client, ids, rows, *, verify=False):
    # Small messages can be fetched together. Prefer a text section for large mail.
    big = ids if verify else [u for u in ids if rows[u]["size"] > 65536]
    try:
        parts = sections(client, big)
    except imaplib.IMAP4.abort:
        raise
    except (ValueError, imaplib.IMAP4.error):
        parts = {}
    groups = {}
    verify_ids = []
    for u in ids:
        if verify and u not in parts:
            continue
        groups.setdefault(parts[u][0] if u in parts else "", []).append(u)
    for section, group in groups.items():
        for batch in batches(group, 12):
            query = f"(UID RFC822.SIZE BODY.PEEK[{section}]<0.{mail.MAX_READ}>)"
            try:
                fetched = mail.fetch_items(client, batch, query)
            except imaplib.IMAP4.abort:
                raise
            except (ValueError, imaplib.IMAP4.error):
                if not section:
                    raise
                fetched = {}
            for u in batch:
                use_part = bool(section and u in fetched and fetched[u][1])
                if section and not use_part:
                    fetched.pop(u, None)
                    fallback = f"(UID RFC822.SIZE BODY.PEEK[]<0.{mail.MAX_READ}>)"
                    fetched.update(mail.fetch_items(client, [u], fallback))
                if u not in fetched:
                    continue
                raw = fetched[u][1]
                if use_part:
                    _, fmt, charset, encoding, size = parts[u]
                    message = EmailMessage()
                    message["Content-Type"] = f'text/{fmt}; charset="{charset}"'
                    message["Content-Transfer-Encoding"] = encoding
                    message.set_payload(raw)
                else:
                    message = mail.parse_email(raw)
                    size = rows[u]["size"]
                if not verify and not use_part and len(raw) < min(size, mail.MAX_READ):
                    verify_ids.append(u)
                body = mail.body_text(message)
                rows[u].update(
                    body=body,
                    partial=(
                        len(raw) < size
                        or len(raw) >= mail.MAX_READ
                        or "\ufffd" in body
                        or (bool(size) and not body)
                    ),
                )

    if verify_ids:
        # Some servers misreport RFC822.SIZE. Check the text section independently.
        load_text(client, verify_ids, rows, verify=True)


def open_folder(client, folder, expected=None):
    mail.select_readonly(client, folder)
    data = client.response("UIDVALIDITY")[1]
    version = (
        int(data[0])
        if data and isinstance(data[0], bytes) and data[0].isdigit()
        else None
    )
    if expected is not None and version != expected:
        raise ValueError("文件夹版本已变化，请重新搜索。")
    return version


def headers(client, ids):
    query = "(UID RFC822.SIZE BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE CC)])"
    result = {}
    for u, (info, raw) in mail.fetch_items(client, ids, query).items():
        msg = mail.parse_email(raw)
        size = re.search(rb"RFC822.SIZE (\d+)", info)
        fields = {k: str(msg[k] or "") for k in ("from", "to", "subject", "date", "cc")}
        result[u] = dict(fields=fields, size=int(size[1]) if size else 0)
    return result


def public_fields(row):
    return {k: row["fields"][k][:1500] for k in ("from", "to", "subject", "date")}


def normalize(value):
    return value.casefold().replace("\r", "").replace("\n", "")


def register_reader(server):
    from mcp.types import ToolAnnotations

    session = Connection()
    atexit.register(session.reset)
    readonly = ToolAnnotations(
        readOnlyHint=True, destructiveHint=False, openWorldHint=True
    )

    @server.tool(annotations=readonly, structured_output=True)
    def list_folders() -> dict[str, Any]:
        """List readable mailbox folders. The default search folder is INBOX."""
        return session.run(lambda c, b: {"folders": list(mail.folders_for(c))})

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
        before_uid: int | None = None,
    ) -> dict[str, Any]:
        """Search one folder. Inclusive dates, default last 90 days. For all history set since.
        Match sender/subject and keyword in From, To, Cc, subject or optionally readable body.
        Use next_before_uid for older pages with the same filters. Report partial results.
        Use batch_read_mail with the returned uidvalidity to read several matches at once.
        """
        if since is None and until is None:
            since = date.today() - timedelta(days=89)
        if until == date.max or (since and until and since > until):
            raise ValueError("请检查日期范围。")
        if not (1 <= limit <= 50 and 1 <= scan_limit <= 500):
            raise ValueError("limit 应为 1–50，scan_limit 应为 1–500。")
        criteria = []
        if since:
            criteria += ["SINCE", mail.date_atom(since)]
        if until:
            criteria += ["BEFORE", mail.date_atom(until + timedelta(days=1))]
        sender, subject, keyword = [
            normalize(x.strip()) for x in (sender, subject, keyword)
        ]

        def query(c, binding):
            version = open_folder(c, folder)
            data = mail.imap_result(c.uid("SEARCH", None, *criteria))
            ids = sorted((int(x) for x in (data[0] or b"").split()), reverse=True)
            page = [u for u in ids if before_uid is None or u < before_uid]
            results, missing, partial = [], [], []
            scanned = hits = 0
            with closing(TextCache(binding, folder, version)) as cache:
                for group in batches(page[:scan_limit], 32 if include_body else 80):
                    rows = cache.get(group)
                    hits += len(rows)
                    new = [u for u in group if u not in rows]
                    rows.update(headers(c, new))
                    candidates, need = set(), []
                    for u in group:
                        if u not in rows:
                            continue
                        fields = rows[u]["fields"]
                        if sender not in normalize(
                            fields["from"]
                        ) or subject not in normalize(fields["subject"]):
                            continue
                        if any(
                            keyword in normalize(fields[k])
                            for k in ("from", "to", "cc", "subject")
                        ):
                            candidates.add(u)
                        elif include_body:
                            need.append(u)
                    fetch = [
                        u for u in need if "body" not in rows[u] or rows[u]["partial"]
                    ]
                    for u in fetch:
                        rows[u].pop("body", None)
                    load_text(c, fetch, rows)
                    cache.put({u: rows[u] for u in new + fetch if u in rows})
                    for u in group:
                        scanned += 1
                        if u not in rows or (u in need and "body" not in rows[u]):
                            missing.append(u)
                            continue
                        if u in need:
                            if rows[u]["partial"]:
                                partial.append(u)
                            if keyword in normalize(rows[u]["body"]):
                                candidates.add(u)
                        if u in candidates:
                            results.append(dict(uid=u, **public_fields(rows[u])))
                        if len(results) == limit:
                            break
                    if len(results) == limit:
                        break
            more = scanned < len(page)
            return dict(
                folder=folder,
                uidvalidity=version,
                since=since.isoformat() if since else None,
                until=until.isoformat() if until else None,
                messages_in_date_range=len(ids),
                scanned=scanned,
                cached_headers=hits,
                partial_search=bool(more or missing or partial),
                next_before_uid=page[scanned - 1] if more else None,
                partially_read_for_keyword=len(partial),
                partial_uids=partial,
                missing_uids=missing,
                messages=results,
            )

        return session.run(query)

    @server.tool(annotations=readonly, structured_output=True)
    def batch_read_mail(
        uids: list[int], folder: str = "INBOX", uidvalidity: int | None = None
    ) -> dict[str, Any]:
        """Read 1–20 selected messages in one folder without marking read. Pass uidvalidity from search.
        No attachments. Report missing UIDs and partial bodies."""
        if not 1 <= len(uids) <= 20 or not all(1 <= u <= 4294967295 for u in uids):
            raise ValueError("请提供 1–20 个有效的 UID。")
        ids = list(dict.fromkeys(uids))

        def read(c, binding):
            version = open_folder(c, folder, uidvalidity)
            # Recheck membership even on a cache hit. Deleted messages must not reappear.
            rows = headers(c, ids)
            with closing(TextCache(binding, folder, version)) as cache:
                old = cache.get(list(rows))
                for u, row in old.items():
                    if (
                        rows[u]["fields"] == row["fields"]
                        and rows[u]["size"] == row["size"]
                        and not row.get("partial", True)
                    ):
                        rows[u] = row
                todo = [u for u in rows if "body" not in rows[u]]
                load_text(c, todo, rows)
                cache.put({u: rows[u] for u in todo if "body" in rows[u]})
            result, missing = [], []
            for u in ids:
                if u not in rows or "body" not in rows[u]:
                    missing.append(u)
                    continue
                row = rows[u]
                result.append(
                    dict(
                        uid=u,
                        folder=folder,
                        uidvalidity=version,
                        **public_fields(row),
                        body=row["body"][:18000],
                        body_may_be_truncated=row["partial"]
                        or len(row["body"]) > 18000,
                    )
                )
            return dict(messages=result, missing_uids=missing, uidvalidity=version)

        return session.run(read)

    @server.tool(annotations=readonly, structured_output=True)
    def read_mail(
        uid: int, folder: str = "INBOX", uidvalidity: int | None = None
    ) -> dict[str, Any]:
        """Read a selected message by UID. For multiple messages prefer batch_read_mail."""
        result = batch_read_mail([uid], folder, uidvalidity)
        if not result["messages"]:
            raise ValueError("未找到邮件，请重新搜索。")
        return result["messages"][0]
