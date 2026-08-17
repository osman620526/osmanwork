import logging

logger = logging.getLogger(__name__)


class Questions:
    def __init__(self, cursor):
        self.cursor = cursor

    def get_all_questions(self):
        """從 SQLite 資料庫取出所有題目 ID。"""
        self.cursor.execute("SELECT id FROM questions")
        rows = self.cursor.fetchall()

        if not rows:
            return []

        # sqlite3 by default returns tuples; keep compatibility.
        if rows and hasattr(rows[0], "keys"):
            return [dict(row) for row in rows]

        return [row[0] for row in rows]

    def get_question_set(self, session_id=None, limit=35):
        """回傳一組題目 ID。

        - 若未提供 session_id，從 questions 表中隨機挑出至多 ``limit`` 題。
        - 若提供 session_id，從 question_sets 表中取回該工作階段對應的題目 ID。

        Args:
            session_id: 要讀取的工作階段 ID；未提供時會建立新的隨機題組。
            limit: 隨機題組的題數，必須是正整數。
        """
        if session_id is None:
            if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
                raise ValueError("limit must be a positive integer")

            self.cursor.execute(
                "SELECT id FROM questions ORDER BY RANDOM() LIMIT ?",
                (limit,),
            )
            rows = self.cursor.fetchall()
            return [row[0] for row in rows]

        self.cursor.execute(
            "SELECT question_id FROM question_sets WHERE session_id = ?",
            (session_id,),
        )
        rows = self.cursor.fetchall()
        return [row[0] for row in rows]

    def get_question_detail(self, question_id):
        """取得單一題目的細節與選項。

        DB schema (questions):
          id TEXT, correct INTEGER, question TEXT, refs TEXT,
          a TEXT, b TEXT, c TEXT, d TEXT,
          correct_letter TEXT

        We treat a/b/c/d as answer options.

        Returns:
          dict with keys: question_id, question, options(list of dict), correct_option_index
        """
        self.cursor.execute(
            """
            SELECT id, question, a, b, c, d, correct_letter
            FROM questions
            WHERE id = ?
            """,
            (question_id,),
        )
        row = self.cursor.fetchone()
        if not row:
            return None

        id, qtext, a, b, c, d, correct_letter = row

        options = [
            {"letter": "A", "text": a},
            {"letter": "B", "text": b},
            {"letter": "C", "text": c},
            {"letter": "D", "text": d},
        ]

        # Map correct_letter to option index
        letter_to_index = {"A": 0, "B": 1, "C": 2, "D": 3}
        correct_option_index = letter_to_index.get((correct_letter or "").strip().upper(), -1)

        return {
            "question_id": id,
            "question": qtext,
            "options": options,
            "correct_option_index": correct_option_index,
        }



    
