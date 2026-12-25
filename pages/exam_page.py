import math
import time
import tkinter as tk

from config import *
from widgets import make_button, make_message_label, show_message, hide_message
from pages.dashboard_base import build_dashboard_shell

CONTENT_WIDTH = 800
LETTERS = "ABCD"


def build_exam_page(root, nav, exam_id):
    user = nav.current_user
    exam = nav.services.exams.get_exam(exam_id)
    questions = nav.services.exams.list_questions(exam_id) if exam else []

    if exam is None or not questions or nav.services.exams.get_attempt(exam_id, user["id"]):
        frame, body = build_dashboard_shell(root, nav, "Exam", BLUE, BLUE_H,
                                            show_logout=False, back_page="student_home")
        tk.Label(body, text="This exam is not available (it may be empty, deleted, or already submitted).",
                 font=(FONT, 13), bg=BG_LIGHT, fg=MUTED).pack(pady=60)
        return frame

    frame, body = build_dashboard_shell(root, nav, exam["title"], BLUE, BLUE_H, show_logout=False)

    total = len(questions)
    index = 0
    answers = {}
    confirm_pending = False
    finished = False
    timer_job = None
    hover_state = [False] * 4

    content = tk.Frame(body, bg=BG_LIGHT)
    content.place(relx=0.5, rely=0.5, anchor="center")
    content.columnconfigure(0, minsize=CONTENT_WIDTH)

    top = tk.Frame(content, bg=BG_LIGHT)
    top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    top.columnconfigure(0, weight=1)

    progress_lbl = tk.Label(top, text="", font=(FONT, 12, "bold"), bg=BG_LIGHT, fg=TEXT)
    progress_lbl.grid(row=0, column=0, sticky="w")

    timer_lbl = tk.Label(top, text="", font=(FONT, 12, "bold"), bg=BG_LIGHT, fg=BLUE)
    timer_lbl.grid(row=0, column=1, sticky="e")

    question_card = tk.Frame(content, bg=CARD, highlightbackground=BORDER,
                             highlightthickness=1, padx=30, pady=24)
    question_card.grid(row=1, column=0, sticky="ew")
    question_card.columnconfigure(0, weight=1)

    question_lbl = tk.Label(question_card, text="", font=(FONT, 15, "bold"), bg=CARD, fg=TEXT,
                            wraplength=CONTENT_WIDTH - 100, justify="center", height=4)
    question_lbl.grid(row=0, column=0, sticky="ew")

    options_card = tk.Frame(content, bg=CARD, highlightbackground=BORDER,
                            highlightthickness=1, padx=16, pady=10)
    options_card.grid(row=2, column=0, sticky="ew", pady=(12, 0))
    options_card.columnconfigure(0, weight=1)

    option_widgets = []
    for i in range(4):
        card = tk.Frame(options_card, bg=CARD, highlightbackground=BORDER,
                        highlightthickness=2, cursor="hand2")
        card.grid(row=i, column=0, sticky="ew", pady=5)
        card.columnconfigure(1, weight=1)

        badge = tk.Label(card, text=LETTERS[i], font=(FONT, 11, "bold"), width=3,
                         bg="#e2e8f0", fg=MUTED, cursor="hand2")
        badge.grid(row=0, column=0, padx=(10, 12), pady=10)

        text_lbl = tk.Label(card, text="", font=(FONT, 12), bg=CARD, fg=TEXT, anchor="w",
                            justify="left", wraplength=CONTENT_WIDTH - 170, cursor="hand2")
        text_lbl.grid(row=0, column=1, sticky="ew", pady=10)

        for w in (card, badge, text_lbl):
            w.bind("<Button-1>", lambda e, n=i + 1: choose(n))
            w.bind("<Enter>", lambda e, n=i: hover(n, True))
            w.bind("<Leave>", lambda e, n=i: hover(n, False))

        option_widgets.append((card, badge, text_lbl))

    message_lbl = make_message_label(content, row=3, columnspan=1,
                                     wraplength=CONTENT_WIDTH - 40, pady=(12, 0))

    nav_row = tk.Frame(content, bg=BG_LIGHT)
    nav_row.grid(row=4, column=0, sticky="ew", pady=(14, 0))
    nav_row.columnconfigure(0, weight=1)
    nav_row.columnconfigure(1, weight=1)

    back_btn = make_button(nav_row, "Back", GRAY, GRAY_H, width=14, command=lambda: go_back())
    back_btn.grid(row=0, column=0, sticky="w")

    next_btn = make_button(nav_row, "Next", BLUE, BLUE_H, width=14, command=lambda: go_next())
    next_btn.grid(row=0, column=1, sticky="e")

    submit_btn = make_button(nav_row, "Submit", GREEN, GREEN_H, width=14, command=lambda: submit())
    submit_btn.grid(row=0, column=1, sticky="e")

    def paint(i):
        card, badge, text_lbl = option_widgets[i]
        selected = answers.get(questions[index]["id"]) == i + 1
        if selected:
            bg, border, badge_bg, badge_fg = "#eff6ff", BLUE, BLUE, "white"
        elif hover_state[i]:
            bg, border, badge_bg, badge_fg = "#f8fafc", "#cbd5e1", "#e2e8f0", MUTED
        else:
            bg, border, badge_bg, badge_fg = CARD, BORDER, "#e2e8f0", MUTED
        card.configure(bg=bg, highlightbackground=border)
        text_lbl.configure(bg=bg)
        badge.configure(bg=badge_bg, fg=badge_fg)

    def hover(i, value):
        hover_state[i] = value
        paint(i)

    def choose(n):
        answers[questions[index]["id"]] = n
        for i in range(4):
            paint(i)

    def show_question():
        nonlocal confirm_pending
        confirm_pending = False
        hide_message(message_lbl)

        q = questions[index]
        progress_lbl.configure(text=f"Question {index + 1} of {total}")
        question_lbl.configure(text=q["text"])
        for i in range(4):
            option_widgets[i][2].configure(text=q["options"][i])
            hover_state[i] = False
            paint(i)

        if index == 0:
            back_btn.grid_remove()
        else:
            back_btn.grid()

        if index == total - 1:
            next_btn.grid_remove()
            submit_btn.grid()
        else:
            submit_btn.grid_remove()
            next_btn.grid()

    def go_next():
        nonlocal index
        if index < total - 1:
            index += 1
            show_question()

    def go_back():
        nonlocal index
        if index > 0:
            index -= 1
            show_question()

    end_time = time.monotonic() + exam["duration_minutes"] * 60

    def cancel_timer():
        nonlocal timer_job
        if timer_job is not None:
            try:
                frame.after_cancel(timer_job)
            except tk.TclError:
                pass
            timer_job = None

    def tick():
        nonlocal timer_job
        remaining = math.ceil(end_time - time.monotonic())
        if remaining <= 0:
            timer_lbl.configure(text="Time left: 00:00", fg=RED)
            submit(auto=True)
            return
        minutes, seconds = divmod(remaining, 60)
        timer_lbl.configure(text=f"Time left: {minutes:02d}:{seconds:02d}",
                            fg=RED if remaining <= 60 else BLUE)
        timer_job = frame.after(1000, tick)

    def on_destroy(event):
        if event.widget is frame:
            cancel_timer()

    frame.bind("<Destroy>", on_destroy)

    def submit(auto=False):
        nonlocal confirm_pending, finished
        if finished:
            return

        unanswered = total - len(answers)
        if not auto and unanswered and not confirm_pending:
            confirm_pending = True
            show_message(message_lbl,
                         f"You have {unanswered} unanswered question(s). "
                         "Press Submit again to finish anyway.", "warning")
            return

        finished = True
        cancel_timer()
        ok, result = nav.services.exams.submit_attempt(exam_id, user["id"], answers)
        show_result(ok, result, auto)

    def show_result(ok, result, auto):
        for w in content.winfo_children():
            w.destroy()

        card = tk.Frame(content, bg=CARD, highlightbackground=BORDER,
                        highlightthickness=1, padx=40, pady=36)
        card.grid(row=0, column=0, sticky="ew")
        card.columnconfigure(0, weight=1)

        tk.Label(card, text="Time's up!" if auto else "Exam submitted",
                 font=(FONT, 22, "bold"), bg=CARD, fg=TEXT).grid(row=0, column=0)

        if not ok:
            detail = "We couldn't record your answers because this exam was already submitted."
            tk.Label(card, text=detail, font=(FONT, 11), bg=CARD, fg=MUTED,
                     wraplength=600).grid(row=1, column=0, pady=(10, 20))
        elif exam["show_result"]:
            score, total_q = result
            percent = round(score * 100 / total_q)
            note = ("Your time ended, so your answers were submitted automatically."
                    if auto else "Your answers have been recorded.")
            tk.Label(card, text=note, font=(FONT, 11), bg=CARD, fg=MUTED).grid(row=1, column=0, pady=(6, 14))
            tk.Label(card, text=f"{score} / {total_q}", font=(FONT, 44, "bold"),
                     bg=CARD, fg=BLUE).grid(row=2, column=0)
            tk.Label(card, text=f"{percent}%", font=(FONT, 16, "bold"),
                     bg=CARD, fg=MUTED).grid(row=3, column=0, pady=(0, 20))
        else:
            detail = "Your answers have been recorded. Your teacher chose not to show results to students."
            tk.Label(card, text=detail, font=(FONT, 11), bg=CARD, fg=MUTED,
                     wraplength=600).grid(row=1, column=0, pady=(10, 20))

        make_button(card, "Back to Exams", BLUE, BLUE_H,
                    command=lambda: nav.show("student_home")).grid(row=4, column=0)

    show_question()
    tick()
    return frame
