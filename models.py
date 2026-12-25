from config import (
    USERNAME_MIN, USERNAME_MAX, PASSWORD_MIN, PASSWORD_MAX,
    AGE_LIMITS, TITLE_MIN, TITLE_MAX, DURATION_RANGE,
    QUESTION_MAX, OPTION_MAX
)
ALLOWED_EMAIL_DOMAINS = {
    "gmail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "edu.eg",
    "fci.bu.edu.eg",
}

COMMON_EMAIL_TYPOS = {
    "gmol.com": "gmail.com",
    "gmial.com": "gmail.com",
    "gamil.com": "gmail.com",
    "gmail.co": "gmail.com",
    "yaho.com": "yahoo.com",
    "yahoo.co": "yahoo.com",
    "hotmial.com": "hotmail.com",
    "outlok.com": "outlook.com",
}


class ValidationError(Exception):
    pass


class ExamRuleError(Exception):
    pass


def validate_username(value):
    value = (value or "").strip()
    if not value:
        raise ValidationError("Username is required.")
    if not (USERNAME_MIN <= len(value) <= USERNAME_MAX):
        raise ValidationError(f"Username must be {USERNAME_MIN}-{USERNAME_MAX} characters.")
    if not value[0].isalpha():
        raise ValidationError("Username must start with a letter.")
    for ch in value:
        if not (ch.isalnum() or ch == "_"):
            raise ValidationError("Username must contain only letters, numbers or underscores.")
    return value


def validate_password(value):
    if not value:
        raise ValidationError("Password is required.")
    if " " in value:
        raise ValidationError("Password must not contain spaces.")
    if len(value) < PASSWORD_MIN:
        raise ValidationError(f"Password must be at least {PASSWORD_MIN} characters.")
    if len(value) > PASSWORD_MAX:
        raise ValidationError(f"Password must be at most {PASSWORD_MAX} characters.")
    has_letter = any(c.isalpha() for c in value)
    has_digit = any(c.isdigit() for c in value)
    if not (has_letter and has_digit):
        raise ValidationError("Password must contain at least one letter and one number.")
    return value


def validate_confirm_password(password, confirm):
    if not confirm:
        raise ValidationError("Please confirm your password.")
    if password != confirm:
        raise ValidationError("Passwords do not match.")
    return confirm


def validate_name(value, label="Name"):
    value = (value or "").strip()
    if not value:
        raise ValidationError(f"{label} is required.")
    if not (2 <= len(value) <= 30):
        raise ValidationError(f"{label} must be 2-30 characters.")
    for ch in value:
        if not (ch.isalpha() or ch in " -'"):
            raise ValidationError(f"{label} must contain letters only.")
    return value


def validate_phone(value):
    value = (value or "").strip()
    if not value:
        raise ValidationError("Phone number is required.")
    if not (value.isdigit() and len(value) == 11 and value[:3] in ("010", "011", "012", "015")):
        raise ValidationError("Enter a valid Egyptian mobile number (11 digits, e.g. 01012345678).")
    return value


def validate_email(value):
    value = (value or "").strip().lower()
    if not value:
        raise ValidationError("Email is required.")
    if len(value) > 100 or " " in value:
        raise ValidationError("Enter a valid email address (e.g. name@example.com).")
    if value.count("@") != 1:
        raise ValidationError("Enter a valid email address (e.g. name@example.com).")

    local, domain = value.split("@")
    if not local or not domain or "." not in domain:
        raise ValidationError("Enter a valid email address (e.g. name@example.com).")

    parts = domain.split(".")
    if any(not p for p in parts) or len(parts[-1]) < 2 or not parts[-1].isalpha():
        raise ValidationError("Enter a valid email address (e.g. name@example.com).")
    
    if domain in COMMON_EMAIL_TYPOS:
        suggested = COMMON_EMAIL_TYPOS[domain]
        raise ValidationError(f"Email domain '{domain}' looks wrong. Did you mean '{suggested}'?")
    
    if domain not in ALLOWED_EMAIL_DOMAINS:
        raise ValidationError("Use a supported email domain (e.g. gmail.com, outlook.com, yahoo.com).")
    return value


def validate_age(value, role):
    value = str(value or "").strip()
    if not value:
        raise ValidationError("Age is required.")
    if not value.isdigit():
        raise ValidationError("Age must be a number.")
    age = int(value)
    low, high = AGE_LIMITS.get(role, (15, 80))
    if not (low <= age <= high):
        raise ValidationError(f"Age must be between {low} and {high}.")
    return age


def validate_institution(value):
    value = (value or "").strip()
    if not value:
        raise ValidationError("Institution is required.")
    if not (2 <= len(value) <= 60):
        raise ValidationError("Institution must be 2-60 characters.")
    return value


class User:
    """الكلاس الأب لكل المستخدمين (Student / Teacher / Admin)."""
    role = ""

    def __init__(self, username="", first_name="", last_name="", phone="",
                 email="", age=None, password="", confirm_password="", user_id=None):
        self.id = user_id
        self.username = username
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.email = email
        self.age = age
        self.password = password
        self.confirm_password = confirm_password

    def validate_login(self):
        self.username = validate_username(self.username)
        self.password = validate_password(self.password)
        return self.username, self.password

    def validate_profile(self, creating=True):
        """التحقق من بيانات الحساب الأساسية."""
        self.username = validate_username(self.username)
        self.first_name = validate_name(self.first_name, "First name")
        self.last_name = validate_name(self.last_name, "Last name")
        self.phone = validate_phone(self.phone)
        self.email = validate_email(self.email)
        self.age = validate_age(self.age, self.role)

        if creating or self.password or self.confirm_password:
            self.password = validate_password(self.password)
            self.confirm_password = validate_confirm_password(self.password, self.confirm_password)

    def to_dict(self):
        return {
            "id": self.id,
            "role": self.role,
            "username": self.username,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "phone": self.phone,
            "email": self.email,
            "age": self.age,
            "password": self.password,
        }

    def __str__(self):
        return f"{self.role.title()}: {self.first_name} {self.last_name} ({self.username})"


class Student(User):
    role = "student"

    def __init__(self, username="", first_name="", last_name="", phone="",
                 email="", age=None, password="", confirm_password="", user_id=None):
        super().__init__(username, first_name, last_name, phone,
                         email, age, password, confirm_password, user_id)

    def sign_up(self):
        self.validate_profile(creating=True)
        return self.to_dict()


class Teacher(User):
    role = "teacher"

    def __init__(self, username="", first_name="", last_name="", phone="",
                 email="", age=None, password="", confirm_password="",
                 institution="", user_id=None):
        super().__init__(username, first_name, last_name, phone,
                         email, age, password, confirm_password, user_id)
        self.institution = institution

    def validate_profile(self, creating=True):
        super().validate_profile(creating=creating)
        self.institution = validate_institution(self.institution)

    def sign_up(self):
        self.validate_profile(creating=True)
        return self.to_dict()

    def to_dict(self):
        data = super().to_dict()
        data["institution"] = self.institution
        return data


class Admin(User):
    role = "admin"

    # الأدمن ليس له sign_up عام — يُنشأ فقط بواسطة أدمن حالي من طبقة الـ Service
    def create_admin_account(self):
        self.validate_profile(creating=True)
        return self.to_dict()


class Exam:
    """كلاس الامتحان والتحقق من بياناته."""

    def __init__(self, title, duration_minutes, show_result=True, teacher_id=None, exam_id=None):
        self.id = exam_id
        self.teacher_id = teacher_id
        self.title = (title or "").strip()
        self.duration_minutes = str(duration_minutes or "").strip()
        self.show_result = bool(show_result)

    def validate(self):
        if not self.title:
            raise ValidationError("Exam title is required.")
        if not (TITLE_MIN <= len(self.title) <= TITLE_MAX):
            raise ValidationError(f"Exam title must be {TITLE_MIN}-{TITLE_MAX} characters.")
        if not self.duration_minutes or not self.duration_minutes.isdigit():
            raise ValidationError("Duration must be a whole number of minutes.")
        duration = int(self.duration_minutes)
        low, high = DURATION_RANGE
        if not (low <= duration <= high):
            raise ValidationError(f"Duration must be between {low} and {high} minutes.")
        self.duration_minutes = duration
        return True

    def __str__(self):
        return f"Exam({self.title}, {self.duration_minutes} min)"


class Question:
    """كلاس السؤال والتحقق من نصه واختياراته."""
    LETTERS = "ABCD"

    def __init__(self, text, options, correct, exam_id=None, question_id=None):
        self.id = question_id
        self.exam_id = exam_id
        self.text = (text or "").strip()
        self.options = [(o or "").strip() for o in options]
        self.correct = correct

    def validate(self):
        if not self.text:
            raise ValidationError("The question text is required.")
        if len(self.text) > QUESTION_MAX:
            raise ValidationError(f"The question must be at most {QUESTION_MAX} characters.")
        if len(self.options) != 4:
            raise ValidationError("Exactly 4 options are required.")
        seen = set()
        for i, opt in enumerate(self.options):
            if not opt:
                raise ValidationError(f"Answer {self.LETTERS[i]} is required.")
            if len(opt) > OPTION_MAX:
                raise ValidationError(f"Answer {self.LETTERS[i]} must be at most {OPTION_MAX} characters.")
            low = opt.lower()
            if low in seen:
                raise ValidationError(f"Answer {self.LETTERS[i]} is the same as another answer.")
            seen.add(low)
        if self.correct not in (1, 2, 3, 4):
            raise ValidationError("Select which answer is the correct one.")
        return True

    def __str__(self):
        return f"Question({self.text[:40]})"
