import tkinter as tk

from config import *
from widgets import make_button


def build_dashboard_shell(root, nav, title, accent, accent_h, show_logout=True, back_page=None):
    """
    الهيكل المشترك للصفحات: شريط علوى فيه العنوان واسم المستخدم (والكود) وزرار Logout أو Back.
    بيرجع (frame, body) - body هو المكان اللى بتحط فيه محتوى الصفحه.
    """
    frame = tk.Frame(root, bg=BG_LIGHT)
    frame.fullscreen = True

    header = tk.Frame(frame, bg=accent, padx=25, pady=14)
    header.pack(fill="x")

    tk.Label(header, text=title, font=(FONT, 16, "bold"),
             bg=accent, fg="white").pack(side="left")

    if back_page:
        make_button(header, "Back", accent_h, TEXT, width=10,
                    command=lambda: nav.show(back_page)).pack(side="left", padx=(20, 0))

    if show_logout:
        def logout():
            nav.current_user = None
            nav.show("login")

        make_button(header, "Logout", accent_h, TEXT, command=logout, width=10).pack(side="right")

    user = nav.current_user or {}
    full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
    if user.get("code"):
        full_name += f"  ({user['code']})"
    tk.Label(header, text=full_name, font=(FONT, 11),
             bg=accent, fg="white").pack(side="right", padx=(0, 18))

    body = tk.Frame(frame, bg=BG_LIGHT, padx=30, pady=18)
    body.pack(fill="both", expand=True)

    return frame, body


def build_tabs(parent, accent, tabs, start=0):
    bar = tk.Frame(parent, bg=BG_LIGHT)
    bar.pack(fill="x")
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x")
    content = tk.Frame(parent, bg=BG_LIGHT)
    content.pack(fill="both", expand=True, pady=(14, 0))

    state = {"frame": None}
    items = []

    def select(i):
        if state["frame"] is not None:
            state["frame"].destroy()
        page = tabs[i][1](content)
        page.pack(fill="both", expand=True)
        state["frame"] = page
        for j, (btn, underline) in enumerate(items):
            active = (j == i)
            btn.configure(fg=accent if active else MUTED)
            underline.configure(bg=accent if active else BG_LIGHT)

    for i, (label, _) in enumerate(tabs):
        holder = tk.Frame(bar, bg=BG_LIGHT)
        holder.pack(side="left", padx=(0, 6))
        btn = tk.Button(holder, text=label, font=(FONT, 11, "bold"), bg=BG_LIGHT, fg=MUTED,
                        activebackground=BG_LIGHT, activeforeground=accent,
                        relief="flat", bd=0, padx=18, pady=8, cursor="hand2",
                        command=lambda i=i: select(i))
        btn.pack()
        underline = tk.Frame(holder, bg=BG_LIGHT, height=3)
        underline.pack(fill="x")
        items.append((btn, underline))

    select(start)
    return select
