"""Separate local approval window. Closing or timing out cancels delivery."""
import json
import sys
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

def main():
    data = json.load(sys.stdin.buffer)
    root = tk.Tk()
    root.title("163 邮箱 · 核对后发送")
    root.geometry("660x540")
    root.minsize(420, 350)
    tk.Label(root, text="即将真实发信，请核对全部收件人和附件", pady=14).pack()
    bar = tk.Frame(root, pady=14)
    bar.pack(side="bottom")
    box = ScrolledText(root, wrap="char", padx=10, pady=10)
    box.pack(fill="both", expand=True, padx=18)
    for key, title in [("account","发件人"), ("to","收件人"), ("cc","抄送"), ("bcc","密送"),
                       ("files","附件"), ("subject","主题"), ("body","\n正文")]:
        value = data[key]
        if isinstance(value, list):
            value = "、".join(value) or "无"
        box.insert("end", f"{title}　{value}\n")
    box.configure(state="disabled")
    def accept():
        print("SEND", flush=True)
        root.destroy()
    tk.Button(bar, text="取消", width=12, command=root.destroy).pack(side="left", padx=12)
    tk.Button(bar, text="确认发送", width=12, command=accept).pack(side="left", padx=12)
    root.bind("<Escape>", lambda e: root.destroy())
    root.after(115000, root.destroy)
    root.lift()
    root.mainloop()

if __name__ == "__main__":
    main()
