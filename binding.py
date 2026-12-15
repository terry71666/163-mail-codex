"""Local desktop UI. No web view, telemetry or remotely loaded resources."""
from __future__ import annotations

import ctypes
import re
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

BG, INK, MUTED = "#ffffff", "#151c30", "#536179"
BLUE, HOVER, SOFT = "#3159e5", "#2444c9", "#f0f4ff"
LINE, SURFACE, ERROR = "#dce1eb", "#f7f8fb", "#b42334"
W, H = 492, 634


def screen(root):
    screen_h, screen_w = root.winfo_screenheight(), root.winfo_screenwidth()
    if sys.platform == "win32":
        from ctypes.wintypes import RECT
        rect = RECT()
        if ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0):
            screen_w, screen_h = rect.right - rect.left, rect.bottom - rect.top
    factor = root.winfo_fpixels("1i") / 96 if sys.platform == "win32" else 1
    return max(.65, min(factor, (screen_h - 76) / H, (screen_w - 30) / W))


def native():
    if sys.platform == "win32":
        ctypes.windll.user32.SetProcessDPIAware()
    root = tk.Tk()
    root.configure(background=BG)
    icon = Path(__file__).with_name("mail163.png")
    if sys.platform == "win32" and icon.is_file():
        root.iconphoto(True,tk.PhotoImage(file=str(icon)))
    return root


def rounded(canvas, x, y, w, h, r, fill, outline="", width=1):
    points = (x+r,y, x+w-r,y, x+w,y, x+w,y+r, x+w,y+h-r, x+w,y+h,
              x+w-r,y+h, x+r,y+h, x,y+h, x,y+h-r, x,y+r, x,y)
    return canvas.create_polygon(*points, smooth=True, splinesteps=24, fill=fill, outline=outline, width=width)


class Window:
    def __init__(self, backend):
        self.backend = backend
        self.root = root = native()
        root.title("Mail163  ·  Codex")
        self.scale = screen(root)
        p = self.p
        root.resizable(False, False)
        root.geometry(f"{p(W)}x{p(H)}")
        self.c = tk.Canvas(root, width=p(W), height=p(H), bg=BG, highlightthickness=0, bd=0)
        self.c.pack(fill="both", expand=True)
        self.controls = []
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.busy = self.full = self.en = False
        self.page = "home"
        self.status = ""
        self.address = self.field()
        self.secret = self.field(show="•")
        self.address.bind("<Return>", lambda _: self.secret.focus_set())
        self.secret.bind("<Return>", lambda _: self.go())
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Escape>", self.back)
        self.home()
        root.after_idle(self.address.focus_set)

    def p(self, v):
        return round(v*self.scale)

    def font(self, size, bold=False):
        family = "PingFang SC" if sys.platform == "darwin" else ("Segoe UI" if self.en else "Microsoft YaHei UI")
        return (family, -self.p(size), "bold" if bold else "normal")

    def t(self, cn, en):
        return en if self.en else cn

    def text(self, x, y, value, size=14, color=INK, bold=False, width=416, anchor="nw"):
        return self.c.create_text(self.p(x), self.p(y), text=value, width=self.p(width),
                                  anchor=anchor, font=self.font(size, bold), fill=color)

    def box(self, x, y, w, h, fill, border="", r=10):
        return rounded(self.c, *[self.p(i) for i in (x,y,w,h,r)], fill, border, self.p(1))

    def button(self, x, y, w, h, label, callback, style="link", size=13):
        normal, over, fg = {
            "link":(BG, SOFT, BLUE), "main":(BLUE, HOVER, BG), "muted":(SURFACE, "#e9edfa", MUTED),
            "active":(BG, BG, BLUE), "plain":(SURFACE, "#eef1f8", MUTED)
        }[style]
        p = self.p
        b = tk.Canvas(self.c, highlightthickness=0, bd=0, bg=SURFACE if style in ("plain","active") else BG,
                      cursor="arrow" if self.busy else "hand2", takefocus=not self.busy)
        b.place(x=p(x), y=p(y), width=p(w), height=p(h))
        shape = rounded(b,p(1),p(1),p(w)-2*p(1),p(h)-2*p(1),p(min(11,h/3)),
                        normal, LINE if style=="active" else "", p(1))
        b.create_text(p(w/2), p(h/2), text=label, font=self.font(size, style in ("active","main")), fill=fg)
        if not self.busy:
            b.bind("<Enter>", lambda _: b.itemconfigure(shape,fill=over))
            b.bind("<Leave>", lambda _: b.itemconfigure(shape,fill=normal))
            b.bind("<FocusIn>", lambda _: b.itemconfigure(shape,outline="#8aa2fb",width=p(2)))
            b.bind("<FocusOut>", lambda _: b.itemconfigure(shape,outline=LINE if style=="active" else "",width=p(1)))
            def fire(event):
                if event.type != tk.EventType.ButtonRelease or (0 <= event.x < p(w) and 0 <= event.y < p(h)):
                    callback()
                return "break"
            for action in ("<ButtonRelease-1>", "<Return>", "<space>"):
                b.bind(action, fire)
        self.controls.append(b)
        return b

    def field(self, **kwargs):
        field = tk.Entry(self.c, bg=BG, fg=INK, bd=0, relief="flat", highlightthickness=0, exportselection=False,
                         insertbackground=BLUE, selectbackground=BLUE, selectforeground=BG,
                         font=self.font(16), disabledbackground=BG, disabledforeground=MUTED, **kwargs)
        field.bind("<FocusIn>", lambda _: self.border(field, True))
        field.bind("<FocusOut>", lambda _: self.border(field, False))
        return field

    def border(self, field, focus):
        if self.page == "home" and hasattr(field, "shape"):
            self.c.itemconfigure(field.shape, outline=BLUE if focus else LINE, width=self.p(1.6 if focus else 1))

    def place_field(self, field, y):
        field.shape = self.box(38,y,416,48,BG,LINE)
        p = self.p
        field.configure(state="disabled" if self.busy else "normal")
        field.place(x=p(52),y=p(y+8),width=p(386),height=p(32))
        self.border(field, field == self.root.focus_get())

    def header(self, page):
        self.page = page
        for widget in self.controls:
            widget.destroy()
        self.controls.clear()
        self.address.place_forget()
        self.secret.place_forget()
        self.c.delete("all")
        p = self.p
        self.box(38,30,34,34,BLUE,r=10)
        self.box(45,40,20,14,BG,r=2)
        self.c.create_line(*[p(i) for i in (45,41,55,48,65,41)], fill=BLUE, width=p(2), joinstyle="round")
        self.text(82,34,"Mail163",17,INK,True)
        self.button(378,31,76,30,self.t("English","中文"),self.language,"muted")
        self.c.create_line(p(38),p(85),p(454),p(85),fill="#edf0f5",width=p(1))

    def language(self):
        if not self.busy:
            self.en = not self.en
            {"home":self.home, "help":self.help_page, "done":self.done}[self.page]()

    def home(self):
        self.header("home")
        t = self.t
        self.text(38,106,t("连接你的 163 邮箱","Connect your 163 Mail"),26,INK,True)
        self.text(38,148,t("在 Codex 里查邮件、找截止时间、起草回复。","Search mail, find deadlines and draft replies in Codex."),14,MUTED)
        self.text(38,199,t("邮箱地址","Email address"),14,INK,True)
        self.text(454,200,t("仅限 @163.com","@163.com only"),13,MUTED,width=190,anchor="ne")
        self.place_field(self.address,226)
        self.text(38,297,t("客户端授权码","App password"),14,INK,True)
        self.button(315 if self.en else 351,290,143 if self.en else 107,32,
                    t("如何获取？","How to get one"),self.help_page)
        self.place_field(self.secret,324)
        self.text(38,383,t("请填网易生成的授权码，勿填邮箱登录密码。","Use the code generated by NetEase, never your login password."),13,MUTED)
        self.box(38,423,416,46,SURFACE)
        self.button(42,427,204,38,t("只读","Read only"),lambda:self.set_mode(False),
                    "plain" if self.full else "active",14)
        self.button(246,427,204,38,t("读写与发信","Manage & send"),lambda:self.set_mode(True),
                    "active" if self.full else "plain",14)
        if self.full:
            detail = t("整理邮件会直接生效，发信前需确认。草稿和附件在本机明文保存。",
                       "Mailbox edits apply immediately. Sending needs confirmation. Drafts and files are saved locally in plain text.")
        else:
            detail = t("仅搜索和阅读，不会标记已读、移动或发送邮件。","Search and read without marking as read, moving or sending.")
        self.text(38,480,detail,13,MUTED)
        self.button(37,529,418,51,t("正在验证…","Verifying…") if self.busy else t("验证并连接","Verify and connect"),
                    self.go,"main",16)
        self.notice()

    def notice(self):
        self.c.delete("notice")
        t = self.t
        messages = {
            "": t("授权码保存在系统凭据库。查询结果会进入 Codex 对话。","Your OS stores the code securely. Results go into Codex chats."),
            "invalid": t("请填写完整的 @163.com 地址和有效授权码。","Enter a full @163.com address and a valid app password."),
            "config": t("Codex 配置冲突或文件不可写。请检查 config.toml。","Check config.toml for a conflict or missing write permission."),
            "move": t("请先将 App 移到「应用程序」，再从那里打开。","Move the app to Applications and reopen it from there."),
            "rejected": t("验证失败。请检查授权码、网络和 IMAP/SMTP 开关。","Check your app password, network and IMAP/SMTP settings."),
            "storage": t("保存失败。请检查系统凭据库和 Codex 配置权限。","Check access to your system keychain and Codex settings."),
            "checking": t("正在连接网易服务器。验证过程不会发信。","Contacting NetEase. No message will be sent."),
        }
        color = MUTED if self.status in ("", "checking") else ERROR
        self.c.create_text(self.p(246),self.p(602),text=messages[self.status],fill=color,
                           font=self.font(12),width=self.p(428),justify="center",tags=("notice",))

    def set_mode(self, value):
        if self.busy:
            return
        self.full = value
        self.status = ""
        self.home()

    def help_page(self):
        if self.busy:
            return
        self.header("help")
        t = self.t
        self.text(38,106,t("获取客户端授权码","Get an app password"),25,INK,True)
        self.text(38,150,t("在网易邮箱网页版操作。这里无需 OpenAI 密钥。","Use NetEase webmail. No OpenAI API key is needed."),14,MUTED)
        steps = [
            (t("进入邮箱设置","Open Settings"),t("登录 mail.163.com，点「设置」，找到 POP3/SMTP/IMAP。","Sign in at mail.163.com. In 设置 (Settings), open POP3/SMTP/IMAP.")),
            (t("开启 IMAP/SMTP 服务","Enable IMAP/SMTP"),t("点「开启」，按网易的提示完成手机验证。","Select 开启 (Enable) and complete phone verification if asked.")),
            (t("生成并复制授权码","Generate and copy the code"),t("已开启服务？选「新增授权密码」或「授权密码管理」，生成后粘贴回本窗口。","Look for 新增授权密码 or 授权密码管理. Generate the code, then paste it in this app.")),
        ]
        for i,(name,detail) in enumerate(steps):
            y = 207 + i*99
            self.box(38,y,32,32,SOFT,r=16)
            self.text(54,y+16,str(i+1),14,BLUE,True,anchor="center")
            self.text(85,y,name,15,INK,True,width=367)
            self.text(85,y+28,detail,14,MUTED,width=367)
        self.button(37,508,418,50,t("打开 163 邮箱网页版","Open 163 webmail"),lambda:webbrowser.open("https://mail.163.com/"),"main",15)
        self.button(37,568,418,38,t("返回绑定","Back to setup"),self.home,"link",14)

    def go(self):
        if self.busy or self.page != "home":
            return
        addr, code = self.address.get().strip().lower(), self.secret.get().strip()
        if not re.fullmatch(r"[a-z0-9_.+-]+@163\.com",addr) or not re.fullmatch(r"[!-~]{1,256}",code):
            self.status = "invalid"
            self.notice()
            return
        try:
            self.backend.prepare(self.full)
        except NotADirectoryError:
            self.status = "move"
            self.notice()
            return
        except Exception:
            self.status = "config"
            self.notice()
            return
        self.busy = True
        self.status = "checking"
        self.home()
        future = self.pool.submit(self.backend.verify, addr, code, self.full)

        def finish():
            if not future.done():
                self.root.after(100, finish)
                return
            self.busy = False
            if future.exception():
                self.status = "rejected"
                self.home()
                return
            try:
                self.backend.save(addr, code)
            except Exception:
                self.status = "storage"
                self.home()
                return
            self.secret.config(state="normal")
            self.secret.delete(0,"end")
            self.done()
        self.root.after(80, finish)

    def done(self):
        self.header("done")
        t = self.t
        p = self.p
        self.box(38,123,54,54,"#e1f6ee",r=27)
        self.c.create_line(*[p(i) for i in (53,150,62,159,78,141)],fill="#118576",width=p(3),joinstyle="round",capstyle="round")
        self.text(38,196,t("邮箱已连接","You're connected"),26,INK,True)
        self.text(38,250,t("完全退出 Codex，重新打开并新建本地对话。复制下面这句话测试连接。",
                           "Quit Codex completely, reopen it and start a local chat. Try the prompt below."),15,MUTED)
        prompt = t("请用 mail163 列出我的 163 邮箱文件夹，只显示名称。","Use mail163 to list my 163 mail folders. Show names only.")
        self.box(38,330,416,112,SURFACE)
        self.text(56,349,prompt,15,INK,width=380)
        def copy():
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            self.text(247,487,t("已复制","Copied"),14,BLUE,True,anchor="center")
        self.button(38,456,148,40,t("复制测试语句","Copy prompt"),copy,"link",14)
        self.button(37,529,418,51,t("完成","Done"),self.close,"main",16)

    def back(self, event=None):
        if self.page == "help":
            self.home()
        else:
            self.close()

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()
