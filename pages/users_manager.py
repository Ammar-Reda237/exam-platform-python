import tkinter as tk

from config import *
from models import ValidationError
from widgets import (make_card, field_label, new_entry, make_button, make_message_label,
                     show_message, hide_message, mark_invalid, clear_invalid,
                     make_table, fill_table)

FIELDS = [
    ("username", "Username", None),
    ("first_name", "First Name", None),
    ("last_name", "Last Name", None),
    ("phone", "Phone Number", None),
    ("email", "Email", None),
    ("age", "Age", None),
    ("password", "Password", "*"),
    ("confirm_password", "Confirm Password", "*"),
]
PER_ROW = 5


def build_users_manager(parent, nav, role):
    accent, accent_h = VIOLET, VIOLET_H
    plural = "Students" if role == "student" else "Teachers"
    single = "Student" if role == "student" else "Teacher"

    tab = tk.Frame(parent, bg=BG_LIGHT)
    tab.columnconfigure(0, weight=1)
    tab.rowconfigure(1, weight=1)

    count_lbl = tk.Label(tab, text="", font=(FONT, 14, "bold"), bg=BG_LIGHT, fg=TEXT)
    count_lbl.grid(row=0, column=0, sticky="w", pady=(0, 8))

    columns = [
        ("code", "Code", 80, "center"),
        ("username", "Username", 110, "w"),
        ("first_name", "First Name", 110, "w"),
        ("last_name", "Last Name", 110, "w"),
        ("phone", "Phone", 110, "w"),
        ("email", "Email", 190, "w"),
        ("age", "Age", 50, "center"),
    ]
    if role == "teacher":
        columns.append(("institution", "Institution", 150, "w"))
    columns.append(("created", "Created", 140, "w"))

    table, tree = make_table(tab, columns, height=5)
    table.grid(row=1, column=0, sticky="nsew")

    form = make_card(tab, padx=18, pady=12)
    form.grid(row=2, column=0, sticky="ew", pady=(12, 0))
    for c in range(PER_ROW):
        form.columnconfigure(c, weight=1, uniform="f")

    fields = list(FIELDS)
    if role == "teacher":
        fields.append(("institution", "Institution", None))

    entries = {}
    for idx, (key, label_text, show) in enumerate(fields):
        r, c = divmod(idx, PER_ROW)
        cell = tk.Frame(form, bg=CARD)
        cell.grid(row=r, column=c, sticky="ew", padx=6, pady=3)
        cell.columnconfigure(0, weight=1)
        field_label(cell, label_text).grid(row=0, column=0, sticky="w")
        entry = new_entry(cell, accent, width=16, show=show)
        entry.grid(row=1, column=0, sticky="ew", pady=(2, 0), ipady=4)
        entries[key] = entry

    rows_used = (len(fields) + PER_ROW - 1) // PER_ROW

    button_row = tk.Frame(form, bg=CARD)
    button_row.grid(row=rows_used, column=0, columnspan=PER_ROW, sticky="ew", pady=(10, 0), padx=6)

    message_lbl = make_message_label(form, row=rows_used + 1, columnspan=PER_ROW, wraplength=800, pady=(8, 0))

    state = {"id": None, "delete_pending": False}
    users = []

    def refresh():
        nonlocal users
        users = nav.services.admin.list_users(role)
        rows = []
        for u in users:
            values = [u["code"], u["username"], u["first_name"], u["last_name"],
                      u["phone"] or "", u["email"] or "", u["age"] if u["age"] is not None else ""]
            if role == "teacher":
                values.append(u["institution"] or "")
            values.append(u["created_at"])
            rows.append((u["id"], values))
        fill_table(tree, rows)
        count_lbl.configure(text=f"{plural} ({len(users)})")

    def clear_form():
        state["id"] = None
        state["delete_pending"] = False
        for entry in entries.values():
            entry.delete(0, "end")
            clear_invalid(entry)
        tree.selection_remove(tree.selection())

    def read_values():
        values = {}
        for key, entry in entries.items():
            value = entry.get()
            values[key] = value if key in ("password", "confirm_password") else value.strip()
        return values

    def on_select(event):
        sel = tree.selection()
        if not sel:
            return
        user_id = int(sel[0])
        if user_id == state["id"]:
            return
        u = next((u for u in users if u["id"] == user_id), None)
        if u is None:
            return
        state["id"] = user_id
        state["delete_pending"] = False
        hide_message(message_lbl)
        for key, entry in entries.items():
            entry.delete(0, "end")
            clear_invalid(entry)
            if key in ("password", "confirm_password"):
                continue
            value = u.get(key)
            entry.insert(0, "" if value is None else str(value))

    tree.bind("<<TreeviewSelect>>", on_select)

    def add_user():
        hide_message(message_lbl)
        for entry in entries.values():
            clear_invalid(entry)
        values = read_values()
        try:
            nav.services.admin.add_user(role, values)
        except ValidationError as e:
            msg = str(e)
            low = msg.lower()
            for key in entries:
                if key.replace("_", " ") in low:
                    mark_invalid(entries[key])
                    entries[key].focus()
                    break
            show_message(message_lbl, msg, "error")
            return
        clear_form()
        refresh()
        show_message(message_lbl, f"{single} added.", "success")

    def save_changes():
        if state["id"] is None:
            show_message(message_lbl, f"Select a {single.lower()} from the table first.", "warning")
            return
        hide_message(message_lbl)
        for entry in entries.values():
            clear_invalid(entry)
        values = read_values()
        try:
            nav.services.admin.update_user(state["id"], role, values)
        except ValidationError as e:
            msg = str(e)
            low = msg.lower()
            for key in entries:
                if key.replace("_", " ") in low:
                    mark_invalid(entries[key])
                    entries[key].focus()
                    break
            show_message(message_lbl, msg, "error")
            return
        clear_form()
        refresh()
        show_message(message_lbl, f"{single} updated.", "success")

    def delete_user():
        if state["id"] is None:
            show_message(message_lbl, f"Select a {single.lower()} from the table first.", "warning")
            return
        if not state["delete_pending"]:
            state["delete_pending"] = True
            extra = "all their exams and students' results" if role == "teacher" else "all their exam results"
            show_message(message_lbl,
                         f"Delete this {single.lower()} permanently, including {extra}? "
                         "Click Delete again to confirm.", "warning")
            return
        nav.services.admin.delete_user(state["id"], role)
        clear_form()
        refresh()
        show_message(message_lbl, f"{single} deleted.", "success")

    def clear_pressed():
        clear_form()
        hide_message(message_lbl)

    make_button(button_row, f"Add {single}", accent, accent_h, width=14, command=add_user).pack(side="left")
    make_button(button_row, "Save Changes", BLUE, BLUE_H, width=14, command=save_changes).pack(side="left", padx=8)
    make_button(button_row, "Delete", RED, RED_H, width=14, command=delete_user).pack(side="left")
    make_button(button_row, "Clear", GRAY, GRAY_H, width=14, command=clear_pressed).pack(side="left", padx=8)
    tk.Label(button_row, text="Select a row to edit it. Leave the password empty to keep the current one.",
             font=(FONT, 9), bg=CARD, fg=MUTED).pack(side="left", padx=10)

    refresh()
    return tab
