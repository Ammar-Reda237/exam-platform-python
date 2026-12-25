from models import (
    ValidationError, ExamRuleError, User, Student, Teacher, Admin, Exam, Question
)
from database import LOCKED_MSG


class AuthService:
    """مسؤول عن تسجيل الدخول وإنشاء الحسابات والتحقق عبر models.py."""

    def __init__(self, db):
        self.db = db

    def login(self, username, password, role):
        user_obj = User(username=username, password=password)
        clean_user, clean_pass = user_obj.validate_login()
        return self.db.authenticate(clean_user, clean_pass, role)

    def sign_up_student(self, values):
        student = Student(
            username=values["username"],
            first_name=values["first_name"],
            last_name=values["last_name"],
            phone=values["phone"],
            email=values["email"],
            age=values["age"],
            password=values["password"],
            confirm_password=values["confirm_password"],
        )
        data = student.sign_up()
        if self.db.username_exists("student", data["username"]):
            raise ValidationError("This username is already taken. Please choose another one.")
        if self.db.email_exists("student", data["email"]):
            raise ValidationError("This email is already registered. Try signing in instead.")
        ok, msg = self.db.add_user(
            "student", data["username"], data["first_name"], data["last_name"],
            data["phone"], data["email"], data["age"], data["password"]
        )
        if not ok:
            raise ValidationError(msg)
        return True

    def sign_up_teacher(self, values):
        teacher = Teacher(
            username=values["username"],
            first_name=values["first_name"],
            last_name=values["last_name"],
            phone=values["phone"],
            email=values["email"],
            age=values["age"],
            password=values["password"],
            confirm_password=values["confirm_password"],
            institution=values.get("institution", ""),
        )
        data = teacher.sign_up()
        if self.db.username_exists("teacher", data["username"]):
            raise ValidationError("This username is already taken. Please choose another one.")
        if self.db.email_exists("teacher", data["email"]):
            raise ValidationError("This email is already registered. Try signing in instead.")
        ok, msg = self.db.add_user(
            "teacher", data["username"], data["first_name"], data["last_name"],
            data["phone"], data["email"], data["age"], data["password"],
            institution=data["institution"]
        )
        if not ok:
            raise ValidationError(msg)
        return True


class ExamService:
    """مسؤول عن الامتحانات والأسئلة وتسليم الطالب والنتائج."""
    LOCKED_MSG = LOCKED_MSG

    def __init__(self, db):
        self.db = db

    def create_exam(self, teacher_id, title, duration, show_result):
        exam = Exam(title, duration, show_result, teacher_id=teacher_id)
        exam.validate()
        return self.db.create_exam(teacher_id, exam.title, exam.duration_minutes, exam.show_result)

    def update_exam(self, exam_id, teacher_id, title, duration, show_result):
        exam = Exam(title, duration, show_result, teacher_id=teacher_id, exam_id=exam_id)
        exam.validate()
        return self.db.update_exam(exam_id, teacher_id, exam.title, exam.duration_minutes, exam.show_result)

    def delete_exam(self, exam_id, teacher_id):
        return self.db.delete_exam(exam_id, teacher_id)

    def get_exam(self, exam_id):
        return self.db.get_exam(exam_id)

    def list_teacher_exams(self, teacher_id):
        return self.db.list_teacher_exams(teacher_id)

    def list_exams_for_student(self, student_id):
        return self.db.list_exams_for_student(student_id)

    def exam_has_submissions(self, exam_id):
        return self.db.exam_has_submissions(exam_id)

    def list_questions(self, exam_id):
        return self.db.list_questions(exam_id)

    def add_question(self, exam_id, text, options, correct):
        q = Question(text, options, correct, exam_id=exam_id)
        q.validate()
        ok, msg = self.db.add_question(exam_id, q.text, q.options, q.correct)
        if not ok:
            raise ExamRuleError(msg)
        return True

    def update_question(self, question_id, exam_id, text, options, correct):
        q = Question(text, options, correct, exam_id=exam_id, question_id=question_id)
        q.validate()
        ok, msg = self.db.update_question(question_id, exam_id, q.text, q.options, q.correct)
        if not ok:
            raise ExamRuleError(msg)
        return True

    def delete_question(self, question_id, exam_id):
        ok, msg = self.db.delete_question(question_id, exam_id)
        if not ok:
            raise ExamRuleError(msg)
        return True

    def get_attempt(self, exam_id, student_id):
        return self.db.get_attempt(exam_id, student_id)

    def submit_attempt(self, exam_id, student_id, answers):
        return self.db.submit_attempt(exam_id, student_id, answers)

    def list_results(self, teacher_id, exam_id=None):
        return self.db.list_results(teacher_id, exam_id)


class AdminService:
    """مسؤول عن إدارة الطلاب والمدرسين (وإنشاء أدمن جديد بواسطة أدمن حالي)."""

    def __init__(self, db):
        self.db = db

    def list_users(self, role):
        return self.db.list_users(role)

    def _build_user(self, role, values, creating=True):
        kwargs = dict(
            username=values["username"],
            first_name=values["first_name"],
            last_name=values["last_name"],
            phone=values["phone"],
            email=values["email"],
            age=values["age"],
            password=values["password"],
            confirm_password=values["confirm_password"],
        )
        if role == "student":
            obj = Student(**kwargs)
        elif role == "teacher":
            obj = Teacher(institution=values.get("institution", ""), **kwargs)
        else:
            obj = Admin(**kwargs)
        obj.validate_profile(creating=creating)
        return obj.to_dict()

    def add_user(self, role, values):
        data = self._build_user(role, values, creating=True)
        if self.db.username_exists(role, data["username"]):
            raise ValidationError("This username is already taken.")
        if self.db.email_exists(role, data["email"]):
            raise ValidationError("This email is already registered.")
        ok, msg = self.db.add_user(
            role, data["username"], data["first_name"], data["last_name"],
            data["phone"], data["email"], data["age"], data["password"],
            institution=data.get("institution")
        )
        if not ok:
            raise ValidationError(msg)
        return True

    def update_user(self, user_id, role, values):
        data = self._build_user(role, values, creating=False)
        if self.db.username_exists(role, data["username"], exclude_id=user_id):
            raise ValidationError("This username is already taken.")
        if self.db.email_exists(role, data["email"], exclude_id=user_id):
            raise ValidationError("This email is already registered.")
        ok, msg = self.db.update_user(
            user_id, role, data["username"], data["first_name"], data["last_name"],
            data["phone"], data["email"], data["age"],
            institution=data.get("institution"),
            password=data["password"] or None
        )
        if not ok:
            raise ValidationError(msg)
        return True

    def delete_user(self, user_id, role):
        return self.db.delete_user(user_id, role)


class AppServices:
    """تجميعة موحدة لكل الخدمات تُمرّر للـ Navigator والصفحات."""

    def __init__(self, db):
        self.auth = AuthService(db)
        self.exams = ExamService(db)
        self.admin = AdminService(db)
