import os

# مسارات المشروع وإعداداته
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "exam_platform.db")

APP_TITLE = "Online Exam Platform"
WINDOW_SIZE = "1000x700"

# الألوان والخطوط
BG_TOP = "#0f172a"
BG_BOTTOM = "#4338ca"
BG_LIGHT = "#eef2f7"
CARD = "#ffffff"
BORDER = "#e2e8f0"
TEXT = "#0f172a"
MUTED = "#64748b"
ENTRY_BG = "#f8fafc"
ERROR = "#dc2626"

BLUE, BLUE_H = "#2563eb", "#1d4ed8"       # student
GREEN, GREEN_H = "#059669", "#047857"     # teacher
VIOLET, VIOLET_H = "#7c3aed", "#6d28d9"   # admin
GRAY, GRAY_H = "#64748b", "#475569"       # back
RED, RED_H = "#dc2626", "#b91c1c"         # delete / timer
SELECT_BG = "#dbeafe"

ROLE_COLORS = {
    "student": (BLUE, BLUE_H),
    "teacher": (GREEN, GREEN_H),
    "admin": (VIOLET, VIOLET_H),
}

MESSAGE_COLORS = {
    "error": ("#b91c1c", "#fef2f2", "#fecaca"),
    "warning": ("#b45309", "#fffbeb", "#fde68a"),
    "success": ("#047857", "#ecfdf5", "#a7f3d0"),
}

FONT = "Segoe UI"
BTN_WIDTH = 20

# قواعد التحقق من البيانات
USERNAME_MIN, USERNAME_MAX = 4, 20
PASSWORD_MIN, PASSWORD_MAX = 8, 64
AGE_LIMITS = {"student": (15, 60), "teacher": (21, 70), "admin": (18, 80)}

TITLE_MIN, TITLE_MAX = 3, 80
DURATION_RANGE = (1, 300)
QUESTION_MAX, OPTION_MAX = 500, 200

# بيانات الأدمن الافتراضي (تُنشأ أول مرة فقط لو جدول admins فاضي)
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "Admin@123"
