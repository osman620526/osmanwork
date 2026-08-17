import sqlite3
import unittest

from app.models.questions import Questions


class QuestionsTests(unittest.TestCase):
    def test_get_question_set_without_session_id_returns_random_question_ids(self):
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
        cursor.executemany(
            "INSERT INTO questions (id) VALUES (?)",
            [(i,) for i in range(1, 41)],
        )

        questions = Questions(cursor)
        question_ids = questions.get_question_set()

        self.assertEqual(len(question_ids), 35)
        self.assertTrue(set(question_ids).issubset(set(range(1, 41))))

        conn.close()


if __name__ == "__main__":
    unittest.main()
