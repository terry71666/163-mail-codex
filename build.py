"""Reproducible ZIP layout with explicit allowlist. No user environment or settings."""
import hashlib
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent
COMMON = ["index.html", "install.py", "confirm.py", "binding.py", "netease_actions.py", "netease_core.py", "reader.py", "requirements.txt"]
TARGETS = {"windows": "install-windows.cmd", "mac": "install-mac.command"}


def build():
    lines = []
    for target, launcher in TARGETS.items():
        name = "mail163-" + target
        path = ROOT / (name + ".zip")
        with zipfile.ZipFile(path, "w") as z:
            for item in [launcher, *COMMON]:
                blob = (ROOT / item).read_text(encoding="utf-8").encode()
                if item.endswith(".cmd"):
                    blob = blob.replace(b"\n",b"\r\n")
                info = zipfile.ZipInfo(name + "/" + item)
                info.create_system = 3
                info.external_attr = (0o100755 if item == launcher else 0o100644) << 16
                z.writestr(info, blob, compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None and len(z.namelist()) == 1 + len(COMMON)
            assert (z.infolist()[0].external_attr >> 16) & 0o111
        lines.append(hashlib.sha256(path.read_bytes()).hexdigest() + "  " + path.name)
    (ROOT / "SHA256SUMS.txt").write_bytes(("\n".join(lines)+"\n").encode())
    print(*lines,sep="\n")


if __name__ == "__main__":
    build()
