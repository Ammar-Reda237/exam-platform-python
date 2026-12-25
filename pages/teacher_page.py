import tkinter as tk
from tkinter import ttk

from config import *
from widgets import (make_button, make_message_label, show_message, hide_message,
                     make_table, fill_table)
from pages.dashboard_base import build_dashboard_shell, build_tabs


def build_teacher_page(root, nav, tab=0):
    frame, body = build_dashboard_shell(root, nav, "Teacher Dashboard", GREEN, GREEN_H)
    build_tabs(body, GREEN, [
        ("My Exams", lambda parent: build_exams_tab(parent, nav)),
        ("Results", lambda parent: build_results_tab(parent, nav)),
    ], start=tab)
    return frame


def build_exams_tab(parent, nav):
    user = nav.current_user
    tab = tk.Frame(parent, bg=BG_LIGHT)
    tab.columnconfigure(0, weight=1)
    tab.rowconfigure(2, weight=1)

    top = tk.Frame(tab, bg=BG_LIGHT)
    top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    tk.Label(top, text="My Exams", font=(FONT, 16, "bold"), bg=BG_LIGHT, fg=TEXT).pack(side="left")

    message_lbl = make_message_label(tab, row=1, columnspan=1, wraplength=800, pady=(0, 8))

    columns = [
        ("title", "Exam Title", 260, "w"),
        ("questions", "Questions", 90, "center"),
        ("duration", "Time (min)", 90, "center"),
        ("show", "Shows Result", 100, "center"),
        ("subs", "Submissions", 100, "center"),
        ("created", "Created", 150, "w"),
    ]
    table, tree = make_table(tab, columns, height=8)
    table.grid(row=2, column=0, sticky="nsew")

    hint = tk.Label(tab, text="", font=(FONT, 10), bg=BG_LIGHT, fg=MUTED)
    hint.grid(row=3, column=0, sticky="w", pady=(8, 0))

    pending = {"id": None}

    def refresh():
        exams = nav.services.exams.list_teacher_exams(user["id"])
        fill_table(tree, [
            (e["id"], [e["title"], e["question_count"], e["duration_minutes"],
                       "Yes" if e["show_result"] else "No", e["submissions"], e["created_at"]])
            for e in exams
        ])
        hint.configure(text="" if exams else "You haven't created any exams yet. Click \"New Exam\" to start.")

    def selected_id():
        sel = tree.selection()
        return int(sel[0]) if sel else None

    def new_exam():
        nav.show("exam_editor")

    def edit_exam():
        exam_id = selected_id()
        if exam_id is None:
            show_message(message_lbl, "Select an exam from the table first.", "warning")
            return
        nav.show("exam_editor", exam_id=exam_id)

    def delete_exam():
        exam_id = selected_id()
        if exam_id is None:
            show_message(message_lbl, "Select an exam from the table first.", "warning")
            return
        if pending["id"] != exam_id:
            pending["id"] = exam_id
            title = tree.item(str(exam_id), "values")[0]
            show_message(message_lbl,
                         f"Delete \"{title}\" with all its questions and students' results? "
                         "Click Delete Selected again to confirm.", "warning")
            return
        nav.services.exams.delete_exam(exam_id, user["id"])
        pending["id"] = None
        refresh()
        show_message(message_lbl, "Exam deleted.", "success")

    def on_select(event):
        pending["id"] = None
        hide_message(message_lbl)

    tree.bind("<<TreeviewSelect>>", on_select)
    tree.bind("<Double-1>", lambda e: edit_exam() if selected_id() is not None else None)

    make_button(top, "Delete Selected", RED, RED_H, width=16, command=delete_exam).pack(side="right", padx=(8, 0))
    make_button(top, "Edit Selected", BLUE, BLUE_H, width=16, command=edit_exam).pack(side="right", padx=(8, 0))
    make_button(top, "New Exam", GREEN, GREEN_H, width=16, command=new_exam).pack(side="right")

    refresh()
    return tab


def build_results_tab(parent, nav):
    user = nav.current_user
    tab = tk.Frame(parent, bg=BG_LIGHT)
    tab.columnconfigure(0, weight=1)
    tab.rowconfigure(1, weight=1)

    top = tk.Frame(tab, bg=BG_LIGHT)
    top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    tk.Label(top, text="Students' Results", font=(FONT, 16, "bold"), bg=BG_LIGHT, fg=TEXT).pack(side="left")

    exams = nav.services.exams.list_teacher_exams(user["id"])
    choices = {"All exams": None}
    for e in exams:
        choices[f"{e['title']} (#{e['id']})"] = e["id"]

    combo = ttk.Combobox(top, values=list(choices.keys()), state="readonly", width=34, font=(FONT, 10))
    combo.set("All exams")

    columns = [
        ("student", "Student Name", 200, "w"),
        ("code", "Student Code", 110, "center"),
        ("exam", "Exam", 240, "w"),
        ("score", "Score", 80, "center"),
        ("percent", "Percent", 80, "center"),
        ("submitted", "Submitted At", 150, "w"),
    ]
    table, tree = make_table(tab, columns, height=10)
    table.grid(row=1, column=0, sticky="nsew")

    summary = tk.Label(tab, text="", font=(FONT, 10), bg=BG_LIGHT, fg=MUTED)
    summary.grid(row=2, column=0, sticky="w", pady=(8, 0))

    def refresh(event=None):
        results = nav.services.exams.list_results(user["id"], choices.get(combo.get()))
        fill_table(tree, [
            (r["id"], [r["student_name"], r["code"], r["exam_title"],
                       f"{r['score']}/{r['total']}", f"{r['percent']}%", r["submitted_at"]])
            for r in results
        ])
        if results:
            average = round(sum(r["percent"] for r in results) / len(results))
            summary.configure(text=f"{len(results)} submission(s)  •  Average: {average}%")
        else:
            summary.configure(text="No submissions yet.")

    combo.bind("<<ComboboxSelected>>", refresh)
    make_button(top, "Refresh", GRAY, GRAY_H, width=10, command=refresh).pack(side="right", padx=(8, 0))
    combo.pack(side="right")

    refresh()
    return tab
