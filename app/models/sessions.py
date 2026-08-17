from app.models.questions import Questions


class Sessions:
    """Manage records in the `sessions` table.

    Table schema (expected):
        CREATE TABLE "sessions" (
            "session_id" INTEGER,
            "questions_correct" INTEGER,
            "questions_incorrect" INTEGER,
            PRIMARY KEY("session_id" AUTOINCREMENT)
        )

    Notes:
    - `session_id` is an auto-increment primary key in SQLite.
    - When creating a session, both questions counters must start from 0.
    """

    def __init__(self, cursor):
        self.cursor = cursor

    def create_session(self, question_ids=None):
        """Create a session and persist a randomized question set.

        Flow:
        1) Insert new session (questions_correct/incorrect = 0) and get session_id
        2) If no question_ids are given, select a randomized set from Questions
        3) Insert question_ids into question_sets: (question_id, session_id)

        Returns:
            int: Newly created `session_id` (SQLite lastrowid).
        """

        self.cursor.execute(
            """
            INSERT INTO sessions (questions_correct, questions_incorrect)
            VALUES (?, ?)
            """,
            (0, 0),
        )
        session_id = self.cursor.lastrowid

        if question_ids is None:
            qmodel = Questions(self.cursor)
            question_ids = qmodel.get_question_set()

        questions_load = [(qid, session_id) for qid in question_ids]
        if questions_load:
            self.cursor.executemany(
                """
                INSERT INTO question_sets (question_id, session_id)
                VALUES (?, ?)
                """,
                questions_load,
            )

        return session_id

    def session_exists(self, session_id):
        """Return True when a session row exists for the given ID."""
        self.cursor.execute(
            "SELECT 1 FROM sessions WHERE session_id = ? LIMIT 1",
            (session_id,),
        )
        return self.cursor.fetchone() is not None




