import sqlite3
from config import DB_PATH, DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD
from security import hash_password, verify_password

CODE_PREFIX = {"student": "STU", "teacher": "TCH", "admin": "ADM"}
ROLE_TABLES = {"student": "students", "teacher": "teachers", "admin": "admins"}
LOCKED_MSG = "Students have already submitted this exam, so its questions can't be changed."


def make_code(role, user_id):
    return f"{CODE_PREFIX[role]}{user_id:04d}"


class Database:
    """كلاس إدارة قاعدة البيانات SQLite بـ 3 جداول منفصلة للمستخدمين."""

    def __init__(self, path=DB_PATH):
        self.path = path
        self.init_db()

    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    first_name    TEXT NOT NULL,
                    last_name     TEXT NOT NULL,
                    phone         TEXT,
                    email         TEXT UNIQUE COLLATE NOCASE,
                    age           INTEGER,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS teachers (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    first_name    TEXT NOT NULL,
                    last_name     TEXT NOT NULL,
                    phone         TEXT,
                    email         TEXT UNIQUE COLLATE NOCASE,
                    age           INTEGER,
                    institution   TEXT,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS admins (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    first_name    TEXT NOT NULL,
                    last_name     TEXT NOT NULL,
                    phone         TEXT,
                    email         TEXT UNIQUE COLLATE NOCASE,
                    age           INTEGER,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS exams (
                    id               INTEGER PRIMARY KEY AUTOINCREMENT,
                    teacher_id       INTEGER NOT NULL REFERENCES teachers(id) ON DELETE CASCADE,
                    title            TEXT NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    show_result      INTEGER NOT NULL DEFAULT 1,
                    created_at       TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS questions (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id   INTEGER NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
                    text      TEXT NOT NULL,
                    option_a  TEXT NOT NULL,
                    option_b  TEXT NOT NULL,
                    option_c  TEXT NOT NULL,
                    option_d  TEXT NOT NULL,
                    correct   INTEGER NOT NULL CHECK (correct BETWEEN 1 AND 4)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS attempts (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    exam_id      INTEGER NOT NULL REFERENCES exams(id) ON DELETE CASCADE,
                    student_id   INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                    score        INTEGER NOT NULL,
                    total        INTEGER NOT NULL,
                    submitted_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    UNIQUE (exam_id, student_id)
                )
            """)
        self.create_default_admin()

    def create_default_admin(self):
        with self._connect() as conn:
            row = conn.execute("SELECT 1 FROM admins LIMIT 1").fetchone()
        if row is None:
            self.add_user("admin", DEFAULT_ADMIN_USERNAME, "System", "Admin",
                          None, None, None, DEFAULT_ADMIN_PASSWORD)

    def _public_user(self, row, role):
        user = dict(row)
        user.pop("password_hash", None)
        user["role"] = role
        user["code"] = make_code(role, user["id"])
        return user

    def _exists_in_role(self, role, column, value, exclude_id=None):
        table = ROLE_TABLES[role]
        sql = f"SELECT 1 FROM {table} WHERE {column} = ?"
        params = [value]
        if exclude_id is not None:
            sql += " AND id != ?"
            params.append(exclude_id)
        with self._connect() as conn:
            return conn.execute(sql, params).fetchone() is not None

    def username_exists(self, role, username, exclude_id=None):
        return self._exists_in_role(role, "username", username, exclude_id)

    def email_exists(self, role, email, exclude_id=None):
        return self._exists_in_role(role, "email", email, exclude_id)

    def add_user(self, role, username, first_name, last_name, phone, email, age, password, institution=None):
        table = ROLE_TABLES[role]
        try:
            with self._connect() as conn:
                if role == "teacher":
                    conn.execute(
                        f"""INSERT INTO {table}
                           (username, first_name, last_name, phone, email, age, institution, password_hash)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (username, first_name, last_name, phone, email, age, institution, hash_password(password))
                    )
                else:
                    conn.execute(
                        f"""INSERT INTO {table}
                           (username, first_name, last_name, phone, email, age, password_hash)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (username, first_name, last_name, phone, email, age, hash_password(password))
                    )
        except sqlite3.IntegrityError:
            return False, "This username or email is already registered."
        return True, ""

    def authenticate(self, username, password, role):
        table = ROLE_TABLES[role]
        with self._connect() as conn:
            row = conn.execute(f"SELECT * FROM {table} WHERE username = ?", (username,)).fetchone()
        if row is None:
            return "not_found", None
        if not verify_password(password, row["password_hash"]):
            return "wrong_password", None
        return "ok", self._public_user(row, role)

    def list_users(self, role):
        table = ROLE_TABLES[role]
        with self._connect() as conn:
            rows = conn.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
        return [self._public_user(r, role) for r in rows]

    def update_user(self, user_id, role, username, first_name, last_name, phone, email, age,
                    institution=None, password=None):
        table = ROLE_TABLES[role]
        fields = "username = ?, first_name = ?, last_name = ?, phone = ?, email = ?, age = ?"
        params = [username, first_name, last_name, phone, email, age]
        if role == "teacher":
            fields += ", institution = ?"
            params.append(institution)
        if password:
            fields += ", password_hash = ?"
            params.append(hash_password(password))
        params.append(user_id)
        try:
            with self._connect() as conn:
                cur = conn.execute(f"UPDATE {table} SET {fields} WHERE id = ?", params)
                if cur.rowcount == 0:
                    return False, "User not found."
        except sqlite3.IntegrityError:
            return False, "This username or email is already registered."
        return True, ""

    def delete_user(self, user_id, role):
        if role not in ("student", "teacher"):
            return False
        table = ROLE_TABLES[role]
        with self._connect() as conn:
            cur = conn.execute(f"DELETE FROM {table} WHERE id = ?", (user_id,))
            return cur.rowcount > 0

    def create_exam(self, teacher_id, title, duration_minutes, show_result):
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO exams (teacher_id, title, duration_minutes, show_result) VALUES (?, ?, ?, ?)",
                (teacher_id, title, duration_minutes, int(bool(show_result)))
            )
            return cur.lastrowid

    def update_exam(self, exam_id, teacher_id, title, duration_minutes, show_result):
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE exams SET title = ?, duration_minutes = ?, show_result = ? WHERE id = ? AND teacher_id = ?",
                (title, duration_minutes, int(bool(show_result)), exam_id, teacher_id)
            )
            return cur.rowcount > 0

    def delete_exam(self, exam_id, teacher_id):
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM exams WHERE id = ? AND teacher_id = ?", (exam_id, teacher_id))
            return cur.rowcount > 0

    def get_exam(self, exam_id):
        with self._connect() as conn:
            row = conn.execute(
                """SELECT e.*, t.first_name || ' ' || t.last_name AS teacher_name
                   FROM exams e JOIN teachers t ON t.id = e.teacher_id
                   WHERE e.id = ?""", (exam_id,)
            ).fetchone()
        return dict(row) if row else None

    def list_teacher_exams(self, teacher_id):
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT e.*,
                          (SELECT COUNT(*) FROM questions q WHERE q.exam_id = e.id) AS question_count,
                          (SELECT COUNT(*) FROM attempts a WHERE a.exam_id = e.id)  AS submissions
                   FROM exams e WHERE e.teacher_id = ? ORDER BY e.id DESC""", (teacher_id,)
            ).fetchall()
        return [dict(r) for r in rows]

    def list_exams_for_student(self, student_id):
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT e.id, e.title, e.duration_minutes, e.show_result,
                          t.first_name || ' ' || t.last_name AS teacher_name,
                          (SELECT COUNT(*) FROM questions q WHERE q.exam_id = e.id) AS question_count,
                          a.score, a.total
                   FROM exams e
                   JOIN teachers t ON t.id = e.teacher_id
                   LEFT JOIN attempts a ON a.exam_id = e.id AND a.student_id = ?
                   WHERE (SELECT COUNT(*) FROM questions q WHERE q.exam_id = e.id) > 0
                   ORDER BY e.id DESC""", (student_id,)
            ).fetchall()
        return [dict(r) for r in rows]

    def _has_submissions(self, conn, exam_id):
        return conn.execute("SELECT 1 FROM attempts WHERE exam_id = ? LIMIT 1", (exam_id,)).fetchone() is not None

    def exam_has_submissions(self, exam_id):
        with self._connect() as conn:
            return self._has_submissions(conn, exam_id)

    def list_questions(self, exam_id):
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM questions WHERE exam_id = ? ORDER BY id", (exam_id,)).fetchall()
        return [
            {"id": r["id"], "text": r["text"], "correct": r["correct"],
             "options": [r["option_a"], r["option_b"], r["option_c"], r["option_d"]]}
            for r in rows
        ]

    def add_question(self, exam_id, text, options, correct):
        with self._connect() as conn:
            if self._has_submissions(conn, exam_id):
                return False, LOCKED_MSG
            conn.execute(
                """INSERT INTO questions (exam_id, text, option_a, option_b, option_c, option_d, correct)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (exam_id, text, *options, correct)
            )
        return True, ""

    def update_question(self, question_id, exam_id, text, options, correct):
        with self._connect() as conn:
            if self._has_submissions(conn, exam_id):
                return False, LOCKED_MSG
            cur = conn.execute(
                """UPDATE questions SET text = ?, option_a = ?, option_b = ?, option_c = ?, option_d = ?, correct = ?
                   WHERE id = ? AND exam_id = ?""",
                (text, *options, correct, question_id, exam_id)
            )
            if cur.rowcount == 0:
                return False, "Question not found."
        return True, ""

    def delete_question(self, question_id, exam_id):
        with self._connect() as conn:
            if self._has_submissions(conn, exam_id):
                return False, LOCKED_MSG
            cur = conn.execute("DELETE FROM questions WHERE id = ? AND exam_id = ?", (question_id, exam_id))
            if cur.rowcount == 0:
                return False, "Question not found."
        return True, ""

    def get_attempt(self, exam_id, student_id):
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM attempts WHERE exam_id = ? AND student_id = ?",
                               (exam_id, student_id)).fetchone()
        return dict(row) if row else None

    def submit_attempt(self, exam_id, student_id, answers):
        with self._connect() as conn:
            if conn.execute("SELECT 1 FROM attempts WHERE exam_id = ? AND student_id = ?",
                            (exam_id, student_id)).fetchone():
                return False, None
            rows = conn.execute("SELECT id, correct FROM questions WHERE exam_id = ?", (exam_id,)).fetchall()
            score = sum(1 for r in rows if answers.get(r["id"]) == r["correct"])
            total = len(rows)
            conn.execute("INSERT INTO attempts (exam_id, student_id, score, total) VALUES (?, ?, ?, ?)",
                         (exam_id, student_id, score, total))
        return True, (score, total)

    def list_results(self, teacher_id, exam_id=None):
        sql = """SELECT a.id, a.exam_id, e.title AS exam_title, s.id AS student_id,
                        s.first_name, s.last_name, a.score, a.total, a.submitted_at
                 FROM attempts a
                 JOIN exams e ON e.id = a.exam_id
                 JOIN students s ON s.id = a.student_id
                 WHERE e.teacher_id = ?"""
        params = [teacher_id]
        if exam_id is not None:
            sql += " AND e.id = ?"
            params.append(exam_id)
        sql += " ORDER BY a.submitted_at DESC, a.id DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()

        results = []
        for r in rows:
            item = dict(r)
            item["student_name"] = f"{r['first_name']} {r['last_name']}"
            item["code"] = make_code("student", r["student_id"])
            item["percent"] = round(r["score"] * 100 / r["total"]) if r["total"] else 0
            results.append(item)
        return results
