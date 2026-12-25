import tkinter as tk
from tkinter import ttk

from config import *


# ///////////////////////////////////////////////
# background (gradient) - بيتعمل على Canvas ورا كل الصفحات
# ///////////////////////////////////////////////
def hex_to_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def create_gradient_background(root):
    canvas = tk.Canvas(root, highlightthickness=0, bd=0, bg=BG_TOP)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)

    def draw(event=None):
        canvas.delete("grad")
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        r1, g1, b1 = hex_to_rgb(BG_TOP)
        r2, g2, b2 = hex_to_rgb(BG_BOTTOM)
        step = 4
        for y in range(0, h, step):
            t = y / max(h - 1, 1)
            color = "#%02x%02x%02x" % (
                int(r1 + (r2 - r1) * t),
                int(g1 + (g2 - g1) * t),
                int(b1 + (b2 - b1) * t)
            )
            canvas.create_rectangle(0, y, w, y + step, fill=color, outline=color, tags="grad")

        # دوائر ديكور خفيفة
        canvas.create_oval(w * 0.08 - 170, h * 0.18 - 170, w * 0.08 + 170, h * 0.18 + 170,
                           outline="#4f46e5", width=2, tags="grad")
        canvas.create_oval(w * 0.92 - 230, h * 0.88 - 230, w * 0.92 + 230, h * 0.88 + 230,
                           outline="#6366f1", width=2, tags="grad")

    canvas.bind("<Configure>", draw)
    return canvas


# ///////////////////////////////////////////////
# ttk styles (الجداول والـ Combobox)
# ///////////////////////////////////////////////
def setup_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                    rowheight=30, borderwidth=0, font=(FONT, 10))
    style.configure("Treeview.Heading", background="#f1f5f9", foreground=MUTED,
                    font=(FONT, 10, "bold"), relief="flat", padding=(8, 6))
    style.map("Treeview", background=[("selected", SELECT_BG)], foreground=[("selected", TEXT)])
    style.map("Treeview.Heading", background=[("active", "#e2e8f0")])
    style.configure("TCombobox", fieldbackground=ENTRY_BG, background=ENTRY_BG,
                    foreground=TEXT, padding=6, arrowsize=14)
    style.map("TCombobox", fieldbackground=[("readonly", ENTRY_BG)],
              foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", ENTRY_BG)],
              selectforeground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.font", (FONT, 10))


# ///////////////////////////////////////////////
# frames & titles
# ///////////////////////////////////////////////
def make_frame(parent, pady=35):
    return tk.Frame(
        parent,
        bg=CARD,
        padx=45,
        pady=pady,
        highlightbackground=BORDER,
        highlightthickness=1
    )


def make_card(parent, padx=24, pady=20):
    return tk.Frame(
        parent,
        bg=CARD,
        padx=padx,
        pady=pady,
        highlightbackground=BORDER,
        highlightthickness=1
    )


def make_title(parent, text, accent, columnspan=2):
    tk.Label(
        parent,
        text=text,
        font=(FONT, 22, "bold"),
        bg=CARD,
        fg=TEXT
    ).grid(row=0, column=0, columnspan=columnspan, pady=(0, 4))
    # خط ملون صغير تحت العنوان
    tk.Frame(parent, bg=accent, height=3, width=50).grid(
        row=1, column=0, columnspan=columnspan, pady=(0, 16))


# ///////////////////////////////////////////////
# entries (مع حدود حمرا لو الخانه فيها غلط) - بتشتغل مع Entry و Text
# ///////////////////////////////////////////////
def clear_invalid(entry):
    entry.configure(highlightbackground=BORDER, highlightcolor=entry.accent_color)


def mark_invalid(entry):
    entry.configure(highlightbackground=ERROR, highlightcolor=ERROR)


def _on_key(event):
    if event.keysym not in ("Tab", "ISO_Left_Tab", "Shift_L", "Shift_R", "Return"):
        clear_invalid(event.widget)


def style_entry(entry, accent):
    entry.accent_color = accent
    entry.configure(highlightthickness=1,
                    highlightbackground=BORDER,
                    highlightcolor=accent,
                    insertbackground=TEXT)
    entry.bind("<KeyRelease>", _on_key, add="+")


def field_label(parent, text):
    return tk.Label(parent, text=text, font=(FONT, 10, "bold"), bg=CARD, fg=MUTED)


def new_entry(parent, accent, width=24, show=None):
    entry = tk.Entry(
        parent,
        font=(FONT, 12),
        width=width,
        justify="left",
        bg=ENTRY_BG,
        fg=TEXT,
        relief="flat",
        bd=0,
        show=show if show else ""
    )
    style_entry(entry, accent)
    return entry


def make_label(parent, text, row):
    tk.Label(
        parent,
        text=text,
        font=(FONT, 11, "bold"),
        bg=CARD,
        fg=MUTED
    ).grid(row=row, column=0, padx=10, pady=5, sticky="w")


def make_entry(parent, row, accent, show=None):
    entry = new_entry(parent, accent, width=24, show=show)
    entry.grid(row=row, column=1, padx=10, pady=5, ipady=5)
    return entry


# ///////////////////////////////////////////////
# buttons
# ///////////////////////////////////////////////
def make_button(parent, text, color, hover, command=None, width=BTN_WIDTH):
    btn = tk.Button(
        parent,
        text=text,
        font=(FONT, 10, "bold"),
        bg=color,
        fg="white",
        activebackground=hover,
        activeforeground="white",
        relief="flat",
        bd=0,
        width=width,
        pady=8,
        cursor="hand2",
        command=command
    )
    # تغيير اللون لما الماوس يعدي على الزرار
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda e: btn.configure(bg=color))
    return btn


# ///////////////////////////////////////////////
# inline messages (بدل messagebox)
# ///////////////////////////////////////////////
def make_message_label(parent, row, columnspan=2, wraplength=380, pady=(8, 0)):
    label = tk.Label(
        parent,
        text="",
        font=(FONT, 10, "bold"),
        bg=CARD,
        fg=TEXT,
        wraplength=wraplength,
        justify="left",
        anchor="w",
        padx=12,
        pady=9,
        highlightthickness=1
    )
    label.grid(row=row, column=0, columnspan=columnspan, sticky="ew", pady=pady)
    label.grid_remove()   # مخفيه لحد ما نحتاجها
    return label


def show_message(label, text, kind="error"):
    """kind: "error" | "warning" | "success" """
    fg, bg, border = MESSAGE_COLORS[kind]
    label.configure(text=text, fg=fg, bg=bg, highlightbackground=border)
    label.grid()


def hide_message(label):
    label.grid_remove()


# ///////////////////////////////////////////////
# tables (جداول)
# ///////////////////////////////////////////////
def make_table(parent, columns, height=8):
    """
    columns = [(key, العنوان, العرض, anchor), ...]
    بيرجع (container, tree) - حط الـ container بـ pack/grid واشتغل على الـ tree.
    """
    container = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
    container.rowconfigure(0, weight=1)
    container.columnconfigure(0, weight=1)

    tree = ttk.Treeview(container, columns=[c[0] for c in columns],
                        show="headings", height=height, selectmode="browse")
    for key, heading, width, anchor in columns:
        tree.heading(key, text=heading, anchor="w")
        tree.column(key, width=width, minwidth=50, anchor=anchor, stretch=True)

    ysb = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    xsb = ttk.Scrollbar(container, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    ysb.grid(row=0, column=1, sticky="ns")
    xsb.grid(row=1, column=0, sticky="ew")

    tree.tag_configure("odd", background="#f8fafc")
    tree.tag_configure("even", background="#ffffff")
    return container, tree


def fill_table(tree, rows):
    """rows = [(id, [قيم الأعمدة]), ...] - الـ id هو اللى بيرجع من tree.selection()"""
    tree.delete(*tree.get_children())
    for i, (row_id, values) in enumerate(rows):
        tree.insert("", "end", iid=str(row_id), values=list(values),
                    tags=("odd" if i % 2 else "even",))


# ///////////////////////////////////////////////
# scrollable frame (للكروت اللى كتير)
# ///////////////////////////////////////////////
class ScrollableFrame(tk.Frame):
    """ضيف الودجتس جوه self.inner - والسكرول بالماوس بيشتغل لما الماوس يبقى فوقه."""

    def __init__(self, parent, bg=BG_LIGHT):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfigure(self._window, width=e.width))

        self.bind_all("<MouseWheel>", self._on_wheel, add="+")
        self.bind_all("<Button-4>", self._on_wheel, add="+")
        self.bind_all("<Button-5>", self._on_wheel, add="+")
        self.bind("<Destroy>", self._on_destroy)

    def _on_destroy(self, event):
        if event.widget is self:
            for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
                self.unbind_all(seq)

    def _on_wheel(self, event):
        try:
            widget = self.winfo_containing(event.x_root, event.y_root)
        except (KeyError, tk.TclError):
            return
        while widget is not None:
            if widget is self:
                if self.inner.winfo_height() > self.canvas.winfo_height():
                    num = getattr(event, "num", None)
                    if num == 4:
                        step = -1
                    elif num == 5:
                        step = 1
                    else:
                        step = -1 if event.delta > 0 else 1
                    self.canvas.yview_scroll(step, "units")
                return
            widget = widget.master
