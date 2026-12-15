"""Opt-in Windows CI visual checks. Captures only a fresh unbound test window."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))


def capture():
    if sys.platform != "win32":
        raise SystemExit("Windows render check only")
    from PIL import ImageGrab
    from binding import Window
    import ctypes
    from ctypes import wintypes
    from time import monotonic

    output=Path("render")
    output.mkdir(exist_ok=True)
    app=Window(None)
    root=app.root
    root.update_idletasks()
    root.update()

    parent=ctypes.windll.user32.GetParent
    parent.argtypes=[wintypes.HWND]
    parent.restype=wintypes.HWND
    hwnd=parent(root.winfo_id())
    assert hwnd

    def snap(name):
        assert not app.address.get() and not app.secret.get()
        end=monotonic()+0.5
        while monotonic()<end:
            root.update()
        picture=ImageGrab.grab(window=hwnd)
        assert picture.width>310 and picture.height>370, picture.size
        colors=picture.convert("RGB").getcolors(100000)
        assert colors and sum(n for n,(r,g,b) in colors if b>180 and r<100 and g<130)>100, "Window did not render"
        picture.save(output/(name+".png"))
        print("Rendered",name,picture.size)

    try:
        snap("setup-zh")
        app.help_page()
        snap("help-zh")
        app.home()
        app.language()
        app.set_mode(True)
        snap("setup-en")
        app.help_page()
        snap("help-en")
    finally:
        app.close()


if __name__=="__main__":
    capture()
