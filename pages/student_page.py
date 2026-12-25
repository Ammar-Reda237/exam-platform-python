import tkinter as tk

from config import *
from widgets import ScrollableFrame, make_button
from pages.dashboard_base import build_dashboard_shell

COLUMNS = 3


def build_student_page(root, nav):
    frame, body = build_dashboard_shell(root, nav, "Student Dashboard", BLUE, BLUE_H)
    user = nav.current_user

    tk.Label(body, text="Available Exams", font=(FONT, 18, "bold"),
             bg=BG_LIGHT, fg=TEXT).pack(anchor="w")
    tk.Label(body, text="Choose an exam to start. Once you start, the timer can't be paused, "
                        "and each exam can be taken only once.",
             font=(FONT, 10), bg=BG_LIGHT, fg=MUTED).pack(anchor="w", pady=(2, 14))

    exams = nav.services.exams.list_exams_for_student(user["id"])

    if not exams:
        tk.Label(body, text="No exams are available right now. Please check back later.",
                 font=(FONT, 12), bg=BG_LIGHT, fg=MUTED).pack(pady=50)
        return frame

    scroll = ScrollableFrame(body)
    scroll.pack(fill="both", expand=True)

    for c in range(COLUMNS):
        scroll.inner.columnconfigure(c, weight=1, uniform="cards")

    for i, exam in enumerate(exams):
        card = build_exam_card(scroll.inner, nav, exam)
        card.grid(row=i // COLUMNS, column=i % COLUMNS, padx=8, pady=8, sticky="nsew")

    return frame


def build_exam_card(parent, nav, exam):
    card = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
                    padx=20, pady=18)

    tk.Label(card, text=exam["title"], font=(FONT, 13, "bold"), bg=CARD, fg=TEXT,
             wraplength=230, justify="left", anchor="w").pack(fill="x")
    tk.Label(card, text=f"By {exam['teacher_name']}", font=(FONT, 10), bg=CARD,
             fg=MUTED, anchor="w").pack(fill="x", pady=(2, 10))
    tk.Label(card, text=f"{exam['question_count']} questions  •  {exam['duration_minutes']} minutes",
             font=(FONT, 10), bg=CARD, fg=TEXT, anchor="w").pack(fill="x")

    if exam["score"] is not None:
        if exam["show_result"]:
            status = f"Completed  -  Score: {exam['score']}/{exam['total']}"
        else:
            status = "Completed  -  Submitted"
        tk.Label(card, text=status, font=(FONT, 10, "bold"), bg="#ecfdf5", fg="#047857",
                 padx=10, pady=8, anchor="w").pack(fill="x", pady=(14, 0))
    else:
        make_button(card, "Start Exam", BLUE, BLUE_H,
                    command=lambda: nav.show("exam", exam_id=exam["id"])).pack(fill="x", pady=(14, 0))

    return card
