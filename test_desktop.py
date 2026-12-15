"""Test the actual downloadable, with no Python on PATH and no email credentials."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import desktop
import install
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

MAC = sys.platform == "darwin"
WIN = sys.platform == "win32"
READ = {"list_folders", "read_mail", "search_mail", "batch_read_mail"}


async def handshake(entry, env):
    params = StdioServerParameters(command=entry["command"], args=entry["args"], env=env)
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            return {tool.name for tool in (await client.list_tools()).tools}


class DummyVault:
    previous = "old"

    def get_password(self, *args):
        return self.previous

    def set_password(self, service, key, value):
        self.previous = value


def exercise(package, home):
    download = home / "Downloads 模拟"
    download.mkdir()
    if MAC:
        with zipfile.ZipFile(package) as z:
            assert z.testzip() is None
        subprocess.run(["ditto", "-x", "-k", str(package), str(download)],check=True)
        app = download / "Mail163.app"
        subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True)
        exe = app / "Contents/MacOS/Mail163"
        assert platform.machine() in subprocess.check_output(["lipo","-archs",str(exe)], text=True)
        # Let LaunchServices start the frozen app, not just the source interpreter.
        out = home / "launch.json"
        err = home / "launch.err"
        out.touch()
        err.touch()
        try:
            subprocess.run(["/usr/bin/open", "-W", "-n", "--stdout", str(out), "--stderr",
                            str(err), str(app), "--args", "--self-test"], check=True, timeout=55)
            assert json.loads(out.read_text(encoding="utf-8"))["ui"] == "OK"
        except Exception:
            sys.stderr.buffer.write(err.read_bytes()[-3200:])
            raise
        print("PASS LaunchServices opened the downloaded .app", flush=True)
    else:
        exe = download / package.name
        shutil.copy2(package,exe)
        assert exe.read_bytes()[:2] == b"MZ"
    env = dict(os.environ, CODEX_HOME=str(home/".codex"), HOME=str(home),
               LOCALAPPDATA=str(home/"AppData/Local"), USERPROFILE=str(home), PATH=str(home/"empty"))
    for k in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV", "TCL_LIBRARY", "TK_LIBRARY", "GITHUB_TOKEN", "GH_TOKEN"):
        env.pop(k,None)
    assert not shutil.which("python",path=env["PATH"]) and not shutil.which("python3",path=env["PATH"])
    check = subprocess.run([str(exe),"--self-test"], cwd=home, env=env, capture_output=True, timeout=60)
    if check.returncode:
        sys.stderr.buffer.write(check.stderr[-3600:])
    check.check_returncode()
    data = json.loads(check.stdout)
    assert data["ui"]=="OK" and data["masked"] and data["error_recovery"] and data["version"]==desktop.VERSION
    print("PASS real GUI, masked code, recovery, help, mode switch, system vault and TLS imports:", data, flush=True)
    result = subprocess.run([str(exe),"--vault-test"], cwd=home, capture_output=True, timeout=45)
    if result.returncode:
        sys.stderr.buffer.write(result.stderr[-3000:])
    assert result.returncode == 0 and result.stdout.strip() == b"Vault OK"
    print("PASS system credential store with unique temporary entry, removed after check", flush=True)
    sample = dict(account="demo@163.com",to=["demo@example.org"],cc=[],bcc=[],subject="DEMO_ONLY",
                  body="Draft only / 测试邮件",files=[])
    cancelled = subprocess.run([str(exe),"--confirm-cancel-test"], input=json.dumps(sample).encode(),
                               capture_output=True, timeout=40, env=env, cwd=home)
    if cancelled.returncode:
        sys.stderr.buffer.write(cancelled.stderr[-3000:])
    assert cancelled.returncode == 0 and cancelled.stdout.strip() == b"CANCELLED"
    print("PASS send-confirmation dialog, Unicode draft, cancelled safely", flush=True)
    # Same config and save code as a real bind, with a temporary fake credential store.
    vault = DummyVault()
    with patch.dict(os.environ,env,clear=True), patch.object(desktop,"FROZEN",True), \
            patch.object(desktop.mail,"vault",return_value=vault):
        backend = desktop.Backend()
        original = b'[mcp_servers.untouched]\ncommand = "unrelated"\n'
        install.atomic(backend.config,original)
        for mode in (False,True,False):
            with patch.object(sys,"executable",str(exe)):
                backend.prepare(mode)
                backend.save("demo@163.com","DEMO_ONLY")
            raw = backend.config.read_bytes()
            assert raw.startswith(original) and b"DEMO_ONLY" not in raw and b"demo@163" not in raw
            entry = tomllib.loads(raw.decode())["mcp_servers"]["mail163"]
            assert entry["args"] == ["--mcp"] + (["--full"] if mode else [])
            if WIN and exe.parent==download:
                target = Path(entry["command"])
                assert target.parent!=download and target.is_file()
                exe.unlink()
                exe=target
            # Real client launches only the command that the bind window wrote for Codex.
            names = asyncio.run(asyncio.wait_for(handshake(entry,env),timeout=55))
            assert READ <= names and len(names)==(20 if mode else 4) and ("send_draft" in names)==mode
            print("PASS packaged MCP over stdio,",len(names),"tools, no Python on PATH",flush=True)
    print("PASS no live mail, PATH isolation, Unicode paths, persistent launch, unrelated config unchanged",flush=True)


if __name__ == "__main__":
    if not (MAC or WIN):
        raise SystemExit("Test on the target OS.")
    base = Path(os.environ.get("MAIL163_OUT","dist")).resolve()
    files = sorted(base.glob("Mail163-*.zip" if MAC else "Mail163-*.exe"))
    assert len(files)==1, files
    with tempfile.TemporaryDirectory() as tmp:
        exercise(files[0],Path(tmp))
    print(hashlib.sha256(files[0].read_bytes()).hexdigest(), files[0].name, flush=True)
