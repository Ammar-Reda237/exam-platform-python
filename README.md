# Online Exam Platform (Python, Tkinter & SQLite3)

A modular desktop examination system developed as part of an academic software engineering team project. The application separates database access, domain models, business logic, input validation, and UI pages to keep the codebase organized and maintainable.

## Project Structure
- `database.py` — SQLite3 database connection, schema handling, and data access operations isolated from application logic.
- `models.py` — Core data models representing platform entities.
- `services.py` — Application logic coordinating between models, validation, and the database layer.
- `validation.py` — Centralized input validation rules and error checking.
- `pages/` — Tkinter GUI screens and page components.

## Key Features
- **Layered Architecture:** Clean separation between SQLite database logic (`database.py`), services (`services.py`), models (`models.py`), validation (`validation.py`), and UI (`pages/`).
- **Username & Password Validation:** Applies whitespace trimming (`.strip()`) to usernames while preserving raw passwords, and enforces letter-and-digit checks using `any()`.
- **Email Validation & Typo Detection:** Validates `@` structure, restricts allowed domains (`ALLOWED_EMAIL_DOMAINS`), and detects common domain typos with suggestions (`COMMON_EMAIL_TYPOS`).
- **Flexible Question Validation:** Supports 2 to 4 answer options per question (allowing 2-option True/False and 3-option questions rather than strictly requiring 4 choices).

## How to Run
1. Make sure Python 3 is installed (uses Python's built-in `sqlite3` and `tkinter` modules).
2. Run the project's main entry script from the repository root directory.

## Future Improvements
- Add UI screenshots to document the exam creation and taking flows.
- Expand automated tests for validation and error-handling edge cases.
