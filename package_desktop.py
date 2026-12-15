"""Run natively on Windows x64, macOS arm64 or macOS x86_64."""
from __future__ import annotations

import os
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
MAC = sys.platform == "darwin"
WINDOWS = sys.platform == "win32"
OUTPUT = Path(os.environ.get("MAIL163_OUT", ROOT / "dist")).resolve()


def icon(path):
    image = Image.new("RGBA", (1024,1024), "#00000000")
    draw = ImageDraw.Draw(image)
    inset = 70 if MAC else 16
    draw.rounded_rectangle((inset,inset,1024-inset,1024-inset), radius=210, fill="#3159e5")
    draw.rounded_rectangle((222,307,802,717), radius=62, fill="white")
    draw.line([(215,350),(489,540),(535,540),(809,350)], fill="#3159e5", width=45, joint="curve")
    image.resize((96,96),Image.Resampling.LANCZOS).save(path.with_name("mail163.png"))
    if MAC:
        image.save(path, format="ICNS")
    else:
        image.save(path, format="ICO", sizes=[(s,s) for s in (16,24,32,48,64,128,256)])


def build():
    if not (WINDOWS or MAC):
        raise SystemExit("A native Windows or macOS build host is required.")
    OUTPUT.mkdir(exist_ok=True, parents=True)
    machine = platform.machine().lower()
    if MAC:
        assert machine in ("arm64", "x86_64")
    elif machine != "amd64":
        raise SystemExit("Use the x64 interpreter")
    with tempfile.TemporaryDirectory(prefix="mail163-build-") as tmp:
        work = Path(tmp)
        icon_path = work / ("Mail163.icns" if MAC else "Mail163.ico")
        icon(icon_path)
        name = "Mail163"
        args = [
            sys.executable, "-I", "-B", "-m", "PyInstaller", "--noconfirm",
            "--log-level", "WARN", "--name", name, "--noupx",
            "--icon", str(icon_path), "--copy-metadata", "mcp",
            "--add-data", str(icon_path.with_name("mail163.png")) + os.pathsep + ".",
            "--copy-metadata", "keyring", "--collect-data", "certifi",
            "--collect-data", "jsonschema_specifications",
            "--specpath", str(work), "--workpath", str(work/"obj"),
            "--distpath", str(work/"product"), "--paths", str(ROOT),
        ]
        if MAC:
            args += ["--onedir", "--windowed", "--osx-bundle-identifier", "io.github.mail163.codex",
                     "--target-arch", machine, "--hidden-import", "keyring.backends.macOS"]
        else:
            # Preserve Codex stdio pipes while hiding the console on an Explorer launch.
            args += ["--onefile", "--console", "--hide-console", "hide-early",
                     "--hidden-import", "keyring.backends.Windows", "--hidden-import", "win32cred"]
        subprocess.run([*args, str(ROOT / "desktop.py")], check=True, cwd=ROOT)
        if MAC:
            app = work / "product/Mail163.app"
            package = OUTPUT / ("Mail163-macOS-" + ("AppleSilicon" if machine=="arm64" else "Intel") + ".zip")
            subprocess.run(["codesign","--verify","--deep","--strict",str(app)], check=True)
            subprocess.run(["ditto","-c","-k","--sequesterRsrc","--keepParent",str(app),str(package)], check=True)
        else:
            package = OUTPUT / "Mail163-Windows-x64.exe"
            shutil.copyfile(work / "product/Mail163.exe", package)
        print("Built", package.name, package.stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    build()
