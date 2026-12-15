"""Separate local approval window. Closing or timing out cancels delivery."""
import json
import sys
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from binding import native, screen, INK, MUTED, BG, BLUE, SURFACE

def main(*, cancel_test=False):
    data = json.load(sys.stdin.buffer)
    root = native()
    scale = min(screen(root),(root.winfo_screenwidth()-64)/640)
    p = lambda x: round(scale*x)
    family = "PingFang SC" if sys.platform=="darwin" else "Microsoft YaHei UI"
    root.title("Mail163  ·  确认发信 / Review message")
    root.geometry(f"{p(620)}x{p(570)}")
    root.minsize(p(410),p(340))
    tk.Label(root, text="确认发送这封邮件？",font=(family,-p(21),"bold"),fg=INK,bg=BG).pack(anchor="w",padx=p(25),pady=(p(22),p(6)))
    tk.Label(root, text="请核对收件人、正文和附件。关闭窗口会取消发送。",font=(family,-p(13)),fg=MUTED,bg=BG).pack(anchor="w",padx=p(25),pady=(0,p(18)))
    bar = tk.Frame(root, pady=p(18),bg=BG)
    bar.pack(side="bottom")
    box = ScrolledText(root, wrap="char", padx=p(14), pady=p(14),bg=SURFACE,fg=INK,
                       bd=0, highlightthickness=0,font=(family,-p(14)),spacing3=p(5))
    box.pack(fill="both", expand=True, padx=p(22))
    for key, title in [("account","发件人"), ("to","收件人"), ("cc","抄送"), ("bcc","密送"),
                       ("files","附件"), ("subject","主题"), ("body","\n正文")]:
        value = data[key]
        if isinstance(value, list):
            value = "、".join(value) or "无"
        box.insert("end", f"{title}　{value}\n")
    box.configure(state="disabled")
    def accept():
        if not cancel_test:
            print("SEND", flush=True)
        root.destroy()
    for title,callback in (("取消 / Cancel",root.destroy),("确认发送 / Send", accept)):
        button = tk.Button(bar, text=title, font=(family,-p(14)), width=16, pady=p(7),
                           bg=SURFACE if callback==root.destroy else BLUE,
                           fg=INK if callback==root.destroy else BG, relief="flat",command=callback)
        button.pack(side="left", padx=p(8))
        if callback==root.destroy:
            button.focus_set()
    root.bind("<Escape>", lambda e: root.destroy())
    if cancel_test:
        root.update()
        assert root.winfo_ismapped() and "DEMO_ONLY" in box.get("1.0","end")
        root.after(150,root.destroy)
    root.after(115000, root.destroy)
    root.lift()
    root.mainloop()
    if cancel_test:
        print("CANCELLED",flush=True)

if __name__ == "__main__":
    main()
