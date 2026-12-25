# Online Exam Platform (Python, Tkinter & SQLite3)

A modular desktop examination system developed as part of an academic software engineering team project. The application separates database access, domain models and validation, business services, and UI pages to keep the codebase organized and maintainable.

> **My Contribution:** Focused on OOP modeling, input validation, and service-layer logic (`models.py` and `services.py`).

## Project Structure
- `main.py` — Application entry point that launches the platform.
- `config.py` — Configuration settings and validation constants (`USERNAME_MIN`, `PASSWORD_MIN`, `AGE_LIMITS`, `DURATION_RANGE`, etc.).
- `database.py` — SQLite3 database connection, schema handling, and data access operations isolated from application logic.
- `models.py` — OOP domain models (`User`, `Student`, `Teacher`, `Admin`, `Exam`, `Question`), custom exceptions (`ValidationError`, `ExamRuleError`), and centralized validation rules.
- `services.py` — Service layer (`AuthService`, `ExamService`, `AdminService`) aggregated via `AppServices` to coordinate between models and the database.
- `security.py` — Security-related helper functions.
- `navigation.py` — Navigation flow between application screens.
- `widgets.py` — Reusable Tkinter UI components.
- `pages/` — Tkinter GUI screens and page components.

## Key Features
- **Role-Based OOP Architecture:** `Student`, `Teacher` (with `institution`), and `Admin` (created only by existing admins, with no public sign-up) inherit from a shared `User` base class.
- **Layered Service Pattern:** Clean separation between models/validation (`models.py`), services (`services.py`), SQLite persistence (`database.py`), and UI (`pages/`).
- **Strict Account Validation:**
  - Trims whitespace (`.strip()`) on usernames while preserving raw passwords, rejects spaces in passwords, and enforces letter-and-digit checks using `any()`.
  - Validates Egyptian mobile numbers (11 digits starting with `010`, `011`, `012`, or `015`) and role-based age limits.
  - Supports optional password updates when editing existing users from the admin service.
- **Email Validation & Typo Detection:** Validates `@` structure, restricts allowed domains (`ALLOWED_EMAIL_DOMAINS`, including `edu.eg` and `fci.bu.edu.eg`), and detects common domain typos with suggestions (`COMMON_EMAIL_TYPOS`).
- **Exam & Question Validation:** Validates exam titles and whole-number durations, and enforces 4 unique, non-empty options per multiple-choice question (case-insensitive duplicate check).

## How to Run
1. Make sure Python 3 is installed (uses Python's built-in `sqlite3` and `tkinter` modules).
2. Run `python main.py` from the repository root directory.

## Future Improvements
- Support flexible question option counts (e.g., 2-option True/False and 3-option questions) in addition to 4-option MCQs.
- Add UI screenshots to document the exam creation and taking flows.
- Expand automated tests for validation and error-handling edge cases.
