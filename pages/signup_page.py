import tkinter as tk

from config import *
from models import ValidationError
from widgets import (make_frame, make_title, make_label, make_entry, make_button,
                     make_message_label, show_message, hide_message,
                     mark_invalid, clear_invalid)

TITLES = {
    "student": "Sign Up Form For Students",
    "teacher": "Sign Up Form for Teachers",
}


def build_signup_page(root, nav, role):
    accent, accent_h = ROLE_COLORS[role]

    sign_up_frame = make_frame(root, pady=25)
    make_title(sign_up_frame, TITLES[role], accent)

    fields = [
        ("username", "Username", None),
        ("first_name", "First Name", None),
        ("last_name", "Last Name", None),
        ("phone", "Phone Number", None),
        ("email", "Email", None),
        ("age", "Age", None),
        ("password", "Password", "*"),
        ("confirm_password", "Confirm Password", "*"),
    ]
    if role == "teacher":
        fields.append(("institution", "Institution", None))

    entries = {}
    row = 2
    for key, label_text, show in fields:
        make_label(sign_up_frame, label_text, row)
        entries[key] = make_entry(sign_up_frame, row, accent, show)
        row += 1

    message_lbl = make_message_label(sign_up_frame, row=row, columnspan=2, wraplength=440)
    row += 1

    def confirm():
        hide_message(message_lbl)
        for entry in entries.values():
            clear_invalid(entry)

        values = {key: entry.get() for key, entry in entries.items()}
        for key in values:
            if key not in ("password", "confirm_password"):
                values[key] = values[key].strip()

        try:
            if role == "student":
                nav.services.auth.sign_up_student(values)
            else:
                nav.services.auth.sign_up_teacher(values)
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

        nav.show("login", message=("Account created successfully! You can sign in now.", "success"))

    confirme_sign_up_frame = tk.Frame(sign_up_frame, bg=CARD, pady=5)
    confirme_sign_up_frame.grid(row=row, column=0, columnspan=2, pady=(10, 0))

    confirme_btn = make_button(confirme_sign_up_frame, "Confirm", accent, accent_h, command=confirm)
    confirme_btn.grid(row=0, column=0, padx=6, pady=4)

    back_btn = make_button(confirme_sign_up_frame, "Back to Sign in Form", GRAY, GRAY_H,
                           command=lambda: nav.show("login"))
    back_btn.grid(row=0, column=1, padx=6, pady=4)

    return sign_up_frame
