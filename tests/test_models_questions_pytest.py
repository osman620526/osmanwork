import sqlite3
import pytest

from app.models.questions import Questions


def test_get_all_questions_with_tuple_rows_returns_id_list():   
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
    cursor.executemany("INSERT INTO questions (id) VALUES (?)", [(i,) for i in range(1, 4)])

    q = Questions(cursor)
    result = q.get_all_questions()

    assert isinstance(result, list)
    assert result == [1, 2, 3]

    conn.close()


def test_get_all_questions_with_row_factory_returns_dicts():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
    cursor.executemany("INSERT INTO questions (id) VALUES (?)", [(10,), (20,)])

    q = Questions(cursor)
    result = q.get_all_questions()

    assert isinstance(result, list)
    assert all(isinstance(item, dict) for item in result)
    assert {d.get("id") for d in result} == {10, 20}

    conn.close()


def test_get_question_set_without_session_id_returns_35_or_less():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
    cursor.executemany("INSERT INTO questions (id) VALUES (?)", [(i,) for i in range(1, 41)])

    q = Questions(cursor)
    ids = q.get_question_set()

    assert isinstance(ids, list)
    assert len(ids) == 35
    assert set(ids).issubset(set(range(1, 41)))

    conn.close()


def test_get_question_set_uses_custom_limit():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
    cursor.executemany("INSERT INTO questions (id) VALUES (?)", [(i,) for i in range(1, 11)])

    ids = Questions(cursor).get_question_set(limit=3)

    assert len(ids) == 3
    assert set(ids).issubset(set(range(1, 11)))

    conn.close()


@pytest.mark.parametrize("limit", [0, -1, "3", True])
def test_get_question_set_rejects_invalid_limit(limit):
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")

    with pytest.raises(ValueError, match="limit must be a positive integer"):
        Questions(cursor).get_question_set(limit=limit)

    conn.close()


def test_get_question_set_with_session_id_reads_from_question_sets():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE question_sets (session_id TEXT, question_id INTEGER)")
    cursor.executemany(
        "INSERT INTO question_sets (session_id, question_id) VALUES (?, ?)",
        [("sess1", 101), ("sess1", 102)],
    )

    q = Questions(cursor)
    result = q.get_question_set("sess1")

    assert result == [101, 102]

    conn.close()


def test_get_question_detail_returns_expected_structure_and_mapping():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE questions (id TEXT, question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, correct_letter TEXT)"
    )
    cursor.execute(
        "INSERT INTO questions (id, question, a, b, c, d, correct_letter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            "Q1",
            "What is 2+2?",
            "One",
            "Two",
            "Three",
            "Four",
            " d ",  # include whitespace and uppercase/lower mix to test normalization
        ),
    )

    q = Questions(cursor)
    detail = q.get_question_detail("Q1")

    assert detail is not None
    assert detail["question_id"] == "Q1"
    assert detail["question"] == "What is 2+2?"
    assert isinstance(detail["options"], list) and len(detail["options"]) == 4
    # correct_letter was " d " -> maps to index 3
    assert detail["correct_option_index"] == 3

    conn.close()


def test_get_question_detail_handles_missing_row_returns_none():
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE questions (id TEXT, question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, correct_letter TEXT)"
    )

    q = Questions(cursor)
    assert q.get_question_detail("NO_SUCH") is None

    conn.close()


def test_get_all_questions_empty_db_returns_empty_list():
    """當資料庫中沒有任何題目時，get_all_questions 應回傳空列表"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")

    q = Questions(cursor)
    result = q.get_all_questions()

    assert isinstance(result, list)
    assert result == []

    conn.close()


def test_get_question_set_with_less_than_35_questions_returns_all():
    """當題目數少於 35 時，get_question_set 應回傳所有可用的題目"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY)")
    cursor.executemany("INSERT INTO questions (id) VALUES (?)", [(i,) for i in range(1, 6)])

    q = Questions(cursor)
    ids = q.get_question_set()

    assert isinstance(ids, list)
    assert len(ids) == 5
    assert sorted(ids) == [1, 2, 3, 4, 5]

    conn.close()


def test_get_question_set_with_session_no_rows_returns_empty_list():
    """當 session 在 question_sets 中沒有對應資料時，應回傳空列表"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE question_sets (session_id TEXT, question_id INTEGER)")

    q = Questions(cursor)
    result = q.get_question_set("nonexistent_session")

    assert isinstance(result, list)
    assert result == []

    conn.close()


def test_get_question_detail_with_none_correct_letter_returns_minus_one():
    """當 correct_letter 為 None 時，correct_option_index 應為 -1"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE questions (id TEXT, question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, correct_letter TEXT)"
    )
    cursor.execute(
        "INSERT INTO questions (id, question, a, b, c, d, correct_letter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("Q1", "Test question?", "A1", "A2", "A3", "A4", None),
    )

    q = Questions(cursor)
    detail = q.get_question_detail("Q1")

    assert detail is not None
    assert detail["correct_option_index"] == -1

    conn.close()


def test_get_question_detail_with_empty_correct_letter_returns_minus_one():
    """當 correct_letter 為空字串時，correct_option_index 應為 -1"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE questions (id TEXT, question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, correct_letter TEXT)"
    )
    cursor.execute(
        "INSERT INTO questions (id, question, a, b, c, d, correct_letter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("Q1", "Test question?", "A1", "A2", "A3", "A4", ""),
    )

    q = Questions(cursor)
    detail = q.get_question_detail("Q1")

    assert detail is not None
    assert detail["correct_option_index"] == -1

    conn.close()


def test_get_question_detail_with_invalid_correct_letter_returns_minus_one():
    """當 correct_letter 為無效字母（如 E）時，correct_option_index 應為 -1"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE questions (id TEXT, question TEXT, a TEXT, b TEXT, c TEXT, d TEXT, correct_letter TEXT)"
    )
    cursor.execute(
        "INSERT INTO questions (id, question, a, b, c, d, correct_letter) VALUES (?, ?, ?, ?, ?, ?, ?)",
        ("Q1", "Test question?", "A1", "A2", "A3", "A4", "E"),
    )

    q = Questions(cursor)
    detail = q.get_question_detail("Q1")

    assert detail is not None
    assert detail["correct_option_index"] == -1

    conn.close()
