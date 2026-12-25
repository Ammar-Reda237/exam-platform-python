import tkinter as tk

from config import *
from models import ValidationError, ExamRuleError, Exam, Question
from widgets import (make_card, field_label, new_entry, make_button, make_message_label,
                     show_message, hide_message, mark_invalid, clear_invalid, style_entry,
                     make_table, fill_table)
from pages.dashboard_base import build_dashboard_shell

LETTERS = "ABCD"


def _short(text, limit=60):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 3] + "..."


def build_exam_editor_page(root, nav, exam_id=None, message=None):
    user = nav.current_user
    exam = nav.services.exams.get_exam(exam_id) if exam_id is not None else None

    if exam_id is not None and (exam is None or exam["teacher_id"] != user["id"]):
        frame, body = build_dashboard_shell(root, nav, "Edit Exam", GREEN, GREEN_H, back_page="teacher_home")
        tk.Label(body, text="This exam was not found.", font=(FONT, 13),
                 bg=BG_LIGHT, fg=MUTED).pack(pady=60)
        return frame

    frame, body = build_dashboard_shell(root, nav, "Edit Exam" if exam else "New Exam",
                                        GREEN, GREEN_H, back_page="teacher_home")
    body.columnconfigure(0, weight=2, uniform="cols")
    body.columnconfigure(1, weight=3, uniform="cols")
    body.rowconfigure(0, weight=1)

    left = tk.Frame(body, bg=BG_LIGHT)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
    right = make_card(body, padx=26, pady=20)
    right.grid(row=0, column=1, sticky="nsew")
    right.columnconfigure(0, weight=1)

    settings = make_card(left, padx=22, pady=16)
    settings.pack(fill="x")
    settings.columnconfigure(0, weight=1)
    settings.columnconfigure(1, weight=1)

    tk.Label(settings, text="Exam Settings", font=(FONT, 13, "bold"),
             bg=CARD, fg=TEXT).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

    field_label(settings, "Exam title").grid(row=1, column=0, columnspan=2, sticky="w")
    title_entry = new_entry(settings, GREEN, width=30)
    title_entry.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(2, 10), ipady=5)

    field_label(settings, "Duration (minutes)").grid(row=3, column=0, sticky="w")
    duration_entry = new_entry(settings, GREEN, width=10)
    duration_entry.grid(row=4, column=0, sticky="ew", pady=(2, 10), padx=(0, 10), ipady=5)

    show_var = tk.BooleanVar(value=True)
    tk.Checkbutton(settings, text="Show result to students", variable=show_var, font=(FONT, 10, "bold"),
                   bg=CARD, fg=TEXT, activebackground=CARD, selectcolor=CARD,
                   cursor="hand2", anchor="w").grid(row=4, column=1, sticky="w", pady=(2, 10))

    settings_msg = make_message_label(settings, row=5, columnspan=2, wraplength=340, pady=(0, 8))

    if exam:
        title_entry.insert(0, exam["title"])
        duration_entry.insert(0, str(exam["duration_minutes"]))
        show_var.set(bool(exam["show_result"]))

    def save_exam():
        hide_message(settings_msg)
        clear_invalid(title_entry)
        clear_invalid(duration_entry)

        title = title_entry.get().strip()
        duration = duration_entry.get().strip()

        try:
            Exam(title, duration, show_var.get()).validate()
        except ValidationError as e:
            msg = str(e)
            if "title" in msg.lower():
                mark_invalid(title_entry)
                title_entry.focus()
            else:
                mark_invalid(duration_entry)
                duration_entry.focus()
            show_message(settings_msg, msg, "error")
            return

        if exam is None:
            new_id = nav.services.exams.create_exam(user["id"], title, duration, show_var.get())
            nav.show("exam_editor", exam_id=new_id,
                     message=("Exam created! Now add its questions on the right.", "success"))
        elif nav.services.exams.update_exam(exam_id, user["id"], title, duration, show_var.get()):
            show_message(settings_msg, "Exam settings saved.", "success")
        else:
            show_message(settings_msg, "Couldn't save the exam settings.", "error")

    make_button(settings, "Save Exam" if exam else "Create Exam", GREEN, GREEN_H,
                command=save_exam).grid(row=6, column=0, columnspan=2, sticky="ew")

    if message:
        show_message(settings_msg, message[0], message[1])

    list_card = make_card(left, padx=22, pady=14)
    list_card.pack(fill="both", expand=True, pady=(12, 0))

    tk.Label(right, text="Add / Edit Question", font=(FONT, 13, "bold"),
             bg=CARD, fg=TEXT).grid(row=0, column=0, sticky="w", pady=(0, 8))

    if exam is None:
        tk.Label(list_card, text="The questions will appear here after you create the exam.",
                 font=(FONT, 10), bg=CARD, fg=MUTED, wraplength=320, justify="left").pack(pady=20)
        tk.Label(right, text="Create the exam first (on the left), then add its questions here.",
                 font=(FONT, 11), bg=CARD, fg=MUTED, wraplength=420, justify="left").grid(row=1, column=0, pady=30)
        return frame

    count_lbl = tk.Label(list_card, text="", font=(FONT, 13, "bold"), bg=CARD, fg=TEXT)
    count_lbl.pack(anchor="w", pady=(0, 6))
    table, tree = make_table(list_card, [("n", "#", 40, "center"),
                                         ("text", "Question", 260, "w"),
                                         ("correct", "Correct", 70, "center")], height=4)
    table.pack(fill="both", expand=True)

    questions_cache = []

    def refresh():
        nonlocal questions_cache
        questions_cache = nav.services.exams.list_questions(exam_id)
        fill_table(tree, [(q["id"], [i + 1, _short(q["text"]), LETTERS[q["correct"] - 1]])
                          for i, q in enumerate(questions_cache)])
        count_lbl.configure(text=f"Questions ({len(questions_cache)})")

    if nav.services.exams.exam_has_submissions(exam_id):
        form_msg = make_message_label(right, row=1, columnspan=1, wraplength=420, pady=(0, 0))
        show_message(form_msg, nav.services.exams.LOCKED_MSG, "warning")
        refresh()
        return frame

    field_label(right, "Question").grid(row=1, column=0, sticky="w")
    question_text = tk.Text(right, height=4, wrap="word", font=(FONT, 11), bg=ENTRY_BG,
                            fg=TEXT, relief="flat", bd=0, padx=8, pady=6)
    style_entry(question_text, GREEN)
    question_text.grid(row=2, column=0, sticky="ew", pady=(2, 10))

    field_label(right, "Answers  (select the correct one)").grid(row=3, column=0, sticky="w")
    correct_var = tk.IntVar(value=0)
    option_entries = []
    for i in range(4):
        row_frame = tk.Frame(right, bg=CARD)
        row_frame.grid(row=4 + i, column=0, sticky="ew", pady=3)
        row_frame.columnconfigure(1, weight=1)
        tk.Radiobutton(row_frame, text=LETTERS[i], variable=correct_var, value=i + 1,
                       font=(FONT, 11, "bold"), bg=CARD, fg=TEXT, activebackground=CARD,
                       selectcolor=CARD, cursor="hand2", width=4, anchor="w").grid(row=0, column=0)
        entry = new_entry(row_frame, GREEN, width=40)
        entry.grid(row=0, column=1, sticky="ew", ipady=5)
        option_entries.append(entry)

    form_msg = make_message_label(right, row=9, columnspan=1, wraplength=420, pady=(8, 0))

    field_map = {"text": question_text}
    for i, entry in enumerate(option_entries):
        field_map[f"option_{i}"] = entry

    state = {"id": None, "delete_pending": False}

    def clear_form():
        state["id"] = None
        state["delete_pending"] = False
        question_text.delete("1.0", "end")
        for entry in option_entries:
            entry.delete(0, "end")
        correct_var.set(0)
        for widget in field_map.values():
            clear_invalid(widget)
        tree.selection_remove(tree.selection())

    def on_select(event):
        sel = tree.selection()
        if not sel:
            return
        qid = int(sel[0])
        q = next((q for q in questions_cache if q["id"] == qid), None)
        if q is None:
            return
        state["id"] = qid
        state["delete_pending"] = False
        hide_message(form_msg)
        for widget in field_map.values():
            clear_invalid(widget)
        question_text.delete("1.0", "end")
        question_text.insert("1.0", q["text"])
        for entry, option in zip(option_entries, q["options"]):
            entry.delete(0, "end")
            entry.insert(0, option)
        correct_var.set(q["correct"])

    tree.bind("<<TreeviewSelect>>", on_select)

    def read_and_check():
        hide_message(form_msg)
        for widget in field_map.values():
            clear_invalid(widget)
        text = question_text.get("1.0", "end").strip()
        options = [e.get().strip() for e in option_entries]
        correct = correct_var.get()

        try:
            Question(text, options, correct).validate()
        except ValidationError as e:
            msg = str(e)
            if "question" in msg.lower():
                mark_invalid(question_text)
                question_text.focus()
            else:
                for idx, ch in enumerate(LETTERS):
                    if f"answer {ch.lower()}" in msg.lower():
                        mark_invalid(option_entries[idx])
                        option_entries[idx].focus()
                        break
            show_message(form_msg, msg, "error")
            return None
        return text, options, correct

    def add_question():
        data = read_and_check()
        if data is None:
            return
        try:
            nav.services.exams.add_question(exam_id, *data)
        except ExamRuleError as e:
            show_message(form_msg, str(e), "error")
            return
        clear_form()
        refresh()
        show_message(form_msg, "Question added.", "success")

    def update_question():
        if state["id"] is None:
            show_message(form_msg, "Select a question from the list first.", "warning")
            return
        data = read_and_check()
        if data is None:
            return
        try:
            nav.services.exams.update_question(state["id"], exam_id, *data)
        except ExamRuleError as e:
            show_message(form_msg, str(e), "error")
            return
        clear_form()
        refresh()
        show_message(form_msg, "Question updated.", "success")

    def delete_question():
        if state["id"] is None:
            show_message(form_msg, "Select a question from the list first.", "warning")
            return
        if not state["delete_pending"]:
            state["delete_pending"] = True
            show_message(form_msg, "Delete this question? Click Delete again to confirm.", "warning")
            return
        try:
            nav.services.exams.delete_question(state["id"], exam_id)
        except ExamRuleError as e:
            clear_form()
            refresh()
            show_message(form_msg, str(e), "error")
            return
        clear_form()
        refresh()
        show_message(form_msg, "Question deleted.", "success")

    def clear_pressed():
        clear_form()
        hide_message(form_msg)

    buttons = tk.Frame(right, bg=CARD)
    buttons.grid(row=8, column=0, sticky="ew", pady=(10, 0))
    for c in range(4):
        buttons.columnconfigure(c, weight=1, uniform="b")
    make_button(buttons, "Add Question", GREEN, GREEN_H, width=10, command=add_question).grid(row=0, column=0, sticky="ew", padx=(0, 4))
    make_button(buttons, "Update", BLUE, BLUE_H, width=10, command=update_question).grid(row=0, column=1, sticky="ew", padx=4)
    make_button(buttons, "Delete", RED, RED_H, width=10, command=delete_question).grid(row=0, column=2, sticky="ew", padx=4)
    make_button(buttons, "Clear", GRAY, GRAY_H, width=10, command=clear_pressed).grid(row=0, column=3, sticky="ew", padx=(4, 0))

    refresh()
    return frame
