from config import VIOLET, VIOLET_H
from pages.dashboard_base import build_dashboard_shell, build_tabs
from pages.users_manager import build_users_manager


def build_admin_page(root, nav):
    frame, body = build_dashboard_shell(root, nav, "Admin Dashboard", VIOLET, VIOLET_H)
    build_tabs(body, VIOLET, [
        ("Students", lambda parent: build_users_manager(parent, nav, "student")),
        ("Teachers", lambda parent: build_users_manager(parent, nav, "teacher")),
    ])
    return frame
