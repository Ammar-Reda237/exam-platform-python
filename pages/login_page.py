import tkinter as tk

from config import *
from models import ValidationError, validate_username, validate_password
from widgets import (make_frame, make_button, style_entry, make_message_label,
                     show_message, hide_message, mark_invalid, clear_invalid)

SIGN_IN_TEXT = {
    "student": "Sign in as a Student",
    "teacher": "Sign in as a Teacher",
    "admin": "Sign in as an Admin",
}


def build_login_page(root, nav, message=None):
    Log_in_frame = make_frame(root)
    Log_in_frame.columnconfigure(0, weight=1)

    tk.Label(Log_in_frame, text="ONLINE EXAM PLATFORM", font=(FONT, 9, "bold"),
             bg=CARD, fg=BLUE).grid(row=0, column=0, pady=(0, 6))

    tk.Label(Log_in_frame, text="Login Form", font=(FONT, 26, "bold"),
             bg=CARD, fg=TEXT).grid(row=1, column=0)

    tk.Label(Log_in_frame, text="Welcome back! Please sign in to continue",
             font=(FONT, 10), bg=CARD, fg=MUTED).grid(row=2, column=0, pady=(2, 10))

    tk.Frame(Log_in_frame, bg=BLUE, height=3, width=50).grid(row=3, column=0, pady=(0, 24))

    tk.Label(Log_in_frame, text="Username", font=(FONT, 10, "bold"),
             bg=CARD, fg=MUTED).grid(row=4, column=0, sticky="w", pady=(0, 4))

    username_Entry = tk.Entry(Log_in_frame, font=(FONT, 12), width=38,
                              bg=ENTRY_BG, fg=TEXT, relief="flat", bd=0)
    style_entry(username_Entry, BLUE)
    username_Entry.grid(row=5, column=0, sticky="ew", pady=(0, 16), ipady=8)

    tk.Label(Log_in_frame, text="Password", font=(FONT, 10, "bold"),
             bg=CARD, fg=MUTED).grid(row=6, column=0, sticky="w", pady=(0, 4))

    password_Entry = tk.Entry(Log_in_frame, font=(FONT, 12), width=38,
                              bg=ENTRY_BG, fg=TEXT, relief="flat", bd=0, show="*")
    style_entry(password_Entry, BLUE)
    password_Entry.grid(row=7, column=0, sticky="ew", pady=(0, 8), ipady=8)

    message_lbl = make_message_label(Log_in_frame, row=8, columnspan=1, wraplength=360)

    def sign_in(role):
        hide_message(message_lbl)
        clear_invalid(username_Entry)
        clear_invalid(password_Entry)

        username = username_Entry.get().strip()
        password = password_Entry.get()

        try:
            validate_username(username)
        except ValidationError as e:
            mark_invalid(username_Entry)
            username_Entry.focus()
            show_message(message_lbl, str(e), "error")
            return

        try:
            validate_password(password)
        except ValidationError as e:
            mark_invalid(password_Entry)
            password_Entry.focus()
            show_message(message_lbl, str(e), "error")
            return

        status, user = nav.services.auth.login(username, password, role)

        if status == "ok":
            nav.current_user = user
            nav.show(f"{role}_home")
        elif status == "not_found":
            mark_invalid(username_Entry)
            show_message(message_lbl,
                         "No account found with this username. "
                         "Please create an account using the Sign up buttons below.",
                         "warning")
        elif status == "wrong_password":
            mark_invalid(password_Entry)
            show_message(message_lbl, "Incorrect password. Please try again.", "error")
        elif status == "wrong_role":
            show_message(message_lbl,
                         f"This account is registered as a {user['role']}. "
                         f"Please use the \"{SIGN_IN_TEXT[user['role']]}\" button.",
                         "warning")

    btns_frame = tk.Frame(Log_in_frame, bg=CARD)
    btns_frame.grid(row=9, column=0, sticky="ew", pady=(14, 0))
    btns_frame.columnconfigure(0, weight=1, uniform="b")
    btns_frame.columnconfigure(1, weight=1, uniform="b")

    stu_btn = make_button(btns_frame, SIGN_IN_TEXT["student"], BLUE, BLUE_H,
                          command=lambda: sign_in("student"))
    stu_btn.grid(row=0, column=0, padx=(0, 5), pady=5, sticky="ew")

    teacher_btn = make_button(btns_frame, SIGN_IN_TEXT["teacher"], GREEN, GREEN_H,
                              command=lambda: sign_in("teacher"))
    teacher_btn.grid(row=0, column=1, padx=(5, 0), pady=5, sticky="ew")

    admin_btn = make_button(btns_frame, SIGN_IN_TEXT["admin"], VIOLET, VIOLET_H,
                            command=lambda: sign_in("admin"))
    admin_btn.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")

    divider = tk.Frame(btns_frame, bg=CARD)
    divider.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(22, 12))
    divider.columnconfigure(0, weight=1)
    divider.columnconfigure(2, weight=1)

    tk.Frame(divider, bg=BORDER, height=1).grid(row=0, column=0, sticky="ew")
    sign_up_lbl = tk.Label(divider, text="If You Don't Have an Account!",
                           font=(FONT, 10, "bold"), bg=CARD, fg=MUTED)
    sign_up_lbl.grid(row=0, column=1, padx=12)
    tk.Frame(divider, bg=BORDER, height=1).grid(row=0, column=2, sticky="ew")

    sign_up_frame = tk.Frame(Log_in_frame, bg=CARD)
    sign_up_frame.grid(row=10, column=0, sticky="ew")
    sign_up_frame.columnconfigure(0, weight=1, uniform="s")
    sign_up_frame.columnconfigure(1, weight=1, uniform="s")

    sign_up_student_btn = make_button(sign_up_frame, "Sign up as a Student", BLUE, BLUE_H,
                                      command=lambda: nav.show("student_signup"))
    sign_up_student_btn.grid(row=0, column=0, padx=(0, 5), pady=4, sticky="ew")

    sign_up_teacher_btn = make_button(sign_up_frame, "Sign up as a Teacher", GREEN, GREEN_H,
                                      command=lambda: nav.show("teacher_signup"))
    sign_up_teacher_btn.grid(row=0, column=1, padx=(5, 0), pady=4, sticky="ew")

    if message:
        show_message(message_lbl, message[0], message[1])

    return Log_in_frame
