"""Self-contained entry point for both the local connection screen and Codex."""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)
if not FROZEN:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import install
import netease_core as mail

VERSION = "2.0.0-beta.1"
ON_WINDOWS = sys.platform == "win32"


def user_dir():
    base = Path(os.environ["LOCALAPPDATA"]) if ON_WINDOWS else Path.home() / "Library/Application Support"
    return base / "Mail163Codex"


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def stable_windows_copy(source, target_dir):
    # The download can be deleted after binding. Never replace a running MCP host.
    target = target_dir / "desktop" / checksum(source)[:20] / "Mail163.exe"
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if target.exists() and not target.is_symlink() and checksum(target) == checksum(source):
        return target
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as out:
        temp = Path(out.name)
        with source.open("rb") as src:
            shutil.copyfileobj(src, out)
    try:
        if checksum(temp) != checksum(source):
            raise OSError("Copy failed")
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    return target


class Backend:
    def __init__(self):
        self.config = install.config_path()

    def prepare(self, full):
        if not FROZEN:
            raise ValueError("Use the packaged app to bind a mailbox")
        if self.config.is_symlink():
            raise ValueError("Linked config")
        self.raw = self.config.read_bytes() if self.config.exists() else b""
        exe = Path(sys.executable).resolve()
        if sys.platform == "darwin" and ("AppTranslocation" in exe.parts or "Volumes" in exe.parts):
            raise NotADirectoryError("Move the app to Applications before binding")
        # Detect conflicts before contacting the mail server.
        install.configure(self.raw, exe, full, desktop=True)
        self.exe = exe
        self.full = full

    def verify(self, address, secret, full):
        install.verify(mail, address, secret, full)

    def save(self, address, secret):
        exe = stable_windows_copy(self.exe, user_dir()) if ON_WINDOWS else self.exe
        updated = install.configure(self.raw, exe, self.full, desktop=True)
        install.commit(mail, address, secret, self.config, self.raw, updated)


def gui_test():
    """Exercise the actual widgets in a sandbox. No access to a real account or configuration."""
    import json
    from binding import Window

    class TestBackend:
        def prepare(self, full):
            self.full = full

        def verify(self, address, secret, full):
            assert address == "demo@163.com" and secret == "DEMO_ONLY" and self.full == full
            if not self.full:
                raise ValueError("Simulated rejected code")

        def save(self, address, secret):
            self.saved = bool(self.full and secret == "DEMO_ONLY")

    fake = TestBackend()
    ui = Window(fake)
    ui.root.update()
    assert ui.root.winfo_ismapped()
    assert not ui.full and ui.secret.cget("show") and not ui.secret.get()
    assert ui.address.winfo_width() > 150 and ui.secret.winfo_ismapped()
    ui.language()
    assert ui.en
    ui.language()
    ui.help_page()
    ui.root.update()
    assert ui.page == "help"
    ui.home()
    ui.go()
    assert ui.status == "invalid"
    ui.address.insert(0, "demo@163.com")
    ui.secret.insert(0, "DEMO_ONLY")
    for mode in (False, True):
        ui.set_mode(mode)
        ui.go()
        ui.root.after(7000, ui.root.quit)
        def poll():
            if not ui.busy:
                ui.root.quit()
            else:
                ui.root.after(30, poll)
        poll()
        ui.root.mainloop()
        assert not ui.busy
        if not mode:
            assert ui.status == "rejected" and not hasattr(fake, "saved")
        else:
            assert ui.page == "done" and fake.saved and not ui.secret.get()
    ui.close()
    # Verify the encrypted vault backend can be imported without reading anything.
    assert mail.tls_context().cert_store_stats()["x509_ca"] > 0
    assert mail.vault().priority > 0
    print(json.dumps({"ui":"OK", "version":VERSION, "vault":type(mail.vault()).__name__,
                      "modes":2, "masked":True, "error_recovery":True}), flush=True)


async def serve(app):
    # Avoid a second TextIOWrapper closing the standard handles before the
    # frozen bootloader has flushed them at process exit.
    import anyio
    from mcp.server.stdio import stdio_server
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    async with stdio_server(anyio.wrap_file(sys.stdin), anyio.wrap_file(sys.stdout)) as streams:
        server = app._mcp_server
        await server.run(*streams, server.create_initialization_options())


def main(args):
    if args in (["--mcp"], ["--mcp", "--full"]):
        import asyncio
        import netease_actions as actions
        actions.ROOT = user_dir()
        if args[-1] == "--full":
            actions.ROOT.mkdir(parents=True, exist_ok=True, mode=0o700)
            app = actions.server
        else:
            app = actions.make_reader()
        asyncio.run(serve(app))
    elif args in (["--confirm"], ["--confirm-cancel-test"]):
        import confirm
        confirm.main(cancel_test=args == ["--confirm-cancel-test"])
    elif args == ["--self-test"]:
        gui_test()
    elif args == ["--vault-test"]:
        # An isolated throwaway item. Never open the user's "Mail163Codex.v1" entry.
        from uuid import uuid4
        vault = mail.vault()
        key = ("Mail163-selftest-" + uuid4().hex, "temporary")
        marker = uuid4().hex
        vault.set_password(*key, marker)
        try:
            if vault.get_password(*key) != marker:
                raise RuntimeError("Credential storage verification failed")
        finally:
            vault.delete_password(*key)
        print("Vault OK", flush=True)
    elif not args:
        from binding import Window
        window = Window(Backend())
        window.root.mainloop()
    else:
        raise SystemExit(2)


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("-psn_")])
