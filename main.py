import tkinter as tk

from config import APP_TITLE, WINDOW_SIZE, BG_TOP
from database import Database
from services import AppServices
from navigation import Navigator
from widgets import create_gradient_background, setup_styles
from pages.login_page import build_login_page
from pages.signup_page import build_signup_page
from pages.student_page import build_student_page
from pages.exam_page import build_exam_page
from pages.teacher_page import build_teacher_page
from pages.exam_editor_page import build_exam_editor_page
from pages.admin_page import build_admin_page


def main():
    db = Database()
    services = AppServices(db)

    root = tk.Tk()
    root.title(APP_TITLE)
    root.geometry(WINDOW_SIZE)
    root.resizable(True, True)
    root.configure(bg=BG_TOP)

    setup_styles(root)
    create_gradient_background(root)

    nav = Navigator(root, services)

    nav.register("login", build_login_page)
    nav.register("student_signup", lambda r, n, **kw: build_signup_page(r, n, "student", **kw))
    nav.register("teacher_signup", lambda r, n, **kw: build_signup_page(r, n, "teacher", **kw))

    nav.register("student_home", build_student_page, roles={"student"})
    nav.register("exam", build_exam_page, roles={"student"})
    nav.register("teacher_home", build_teacher_page, roles={"teacher"})
    nav.register("exam_editor", build_exam_editor_page, roles={"teacher"})
    nav.register("admin_home", build_admin_page, roles={"admin"})

    nav.show("login")
    root.mainloop()


if __name__ == "__main__":
    main()
