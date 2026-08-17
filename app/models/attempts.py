import logging

logger = logging.getLogger(__name__)


class Attempts:
    """Store per-question answers.

    Since the DB may not yet include this table, the code will:
    - attempt to insert into `question_attempts`
    - if missing, raise and let routes show a friendly error

    Suggested schema (to be created later by you):

    CREATE TABLE question_attempts (
        attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        selected_answer INTEGER NOT NULL,
        is_correct INTEGER NOT NULL,
        answered_at TEXT DEFAULT (datetime('now'))
    );

    Note: SQLite does not enforce foreign keys unless enabled.
    """

    def __init__(self, cursor):
        self.cursor = cursor

    def ensure_schema(self):
        # Optional: best-effort create table if it doesn't exist.
        # You said you will create it later, but this keeps the app working.
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS question_attempts (
                attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                selected_answer TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                answered_at TEXT DEFAULT (datetime('now'))
            )
            """
        )

    def record_answer(
        self,
        session_id: int,
        question_id: int,
        selected_answer: str,
        is_correct: bool,
    ):
        self.cursor.execute(
            """
            INSERT INTO question_attempts (session_id, question_id, selected_answer, is_correct)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, question_id, selected_answer, 1 if is_correct else 0),
        )

