import logging
import os

from flask import Blueprint, flash, make_response, redirect, render_template, request, session, url_for

from app.models.sessions import Sessions
from app.models.questions import Questions
from app.models.attempts import Attempts
from app.models.databaseConnection import DatabaseConnection


main = Blueprint("main", __name__)
logger = logging.getLogger(__name__)


@main.route("/", methods=["GET", "POST"])
def index():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(project_root, "data", "questions.db")
    session_id = session.get("session_id")
    cookie_session_id = request.cookies.get("session_id")
    data = []

    

    try:
        with DatabaseConnection(db_path) as cursor:
            sessions_model = Sessions(cursor)
            questions = Questions(cursor)

            if isinstance(session_id, str):
                try:
                    session_id = int(session_id)
                except (TypeError, ValueError):
                    session_id = None

            if session_id is None and cookie_session_id is not None:
                try:
                    cookie_session_id = int(cookie_session_id)
                except (TypeError, ValueError):
                    cookie_session_id = None

            if session_id is None and cookie_session_id is not None:
                session_id = cookie_session_id

            if session_id is None or not sessions_model.session_exists(session_id):
                session_id = sessions_model.create_session()

            data = questions.get_question_set(session_id=session_id)

            session["session_id"] = session_id
            session["question_ids"] = list(data)
            session["question_count"] = len(data)
            session["current_index"] = 0
            session["session_started"] = True

        flash("工作階段已啟動，題目已隨機選取。", "success")
    except Exception:
        logger.exception("Failed to start session")
        flash("無法啟動工作階段，請確認資料庫內容。", "danger")

    response = make_response(
        render_template(
            "index.html",
            title="HAM Radio Practice",
            session_id=session.get("session_id") or cookie_session_id,
            question_count=session.get("question_count", 0),
        )
    )
    if session_id is not None:
        response.set_cookie(
            "session_id",
            str(session_id),
            httponly=True,
            samesite="Lax",
        )
    return response


@main.route("/clear-session", methods=["POST"])
def clear_session():
    session.pop("session_id", None)
    session.pop("question_ids", None)
    session.pop("question_count", None)
    session.pop("current_index", None)
    response = make_response(redirect(url_for("main.index")))
    response.delete_cookie("session_id", path="/", samesite="Lax")
    return response


@main.route("/start", methods=["POST"])
def start():
    # compatibility for potential future clients
    return redirect(url_for("main.index"))





@main.route("/exam", methods=["GET"])
def exam():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(project_root, "data", "questions.db")

    session_id = session.get("session_id")
    question_ids = session.get("question_ids") or []
    current_index = int(session.get("current_index", 0) or 0)

    if not session_id or not question_ids:
        flash("請先啟動測驗。", "warning")
        return redirect(url_for("main.index"))

    if current_index >= len(question_ids):
        return redirect(url_for("main.result"))

    question_id = question_ids[current_index]

    try:
        with DatabaseConnection(db_path) as cursor:
            qmodel = Questions(cursor)
            detail = qmodel.get_question_detail(question_id)
    except Exception:
        logger.exception("Failed to load question")
        flash("無法載入題目，請稍後重試。", "danger")
        return redirect(url_for("main.index"))

    if not detail:
        flash("題目資料異常，請重新開始測驗。", "danger")
        return redirect(url_for("main.index"))

    return render_template(
        "exam.html",
        title="HAM Radio Practice - Exam",
        session_id=session_id,
        question=detail,
        index=current_index,
        total=len(question_ids),
    )


@main.route("/exam/answer", methods=["POST"])
def answer():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(project_root, "data", "questions.db")

    session_id = session.get("session_id")
    question_ids = session.get("question_ids") or []
    current_index = int(session.get("current_index", 0) or 0)

    if not session_id or not question_ids:
        flash("請先啟動測驗。", "warning")
        return redirect(url_for("main.index"))

    if current_index >= len(question_ids):
        return redirect(url_for("main.result"))

    selected_letter = (request.form.get("answer") or "").strip().upper()
    if selected_letter not in {"A", "B", "C", "D"}:
        flash("請選擇一個答案。", "warning")
        return redirect(url_for("main.exam"))

    question_id = question_ids[current_index]

    letter_to_index = {"A": 0, "B": 1, "C": 2, "D": 3}
    selected_option_index = letter_to_index[selected_letter]

    try:
        with DatabaseConnection(db_path) as cursor:
            qmodel = Questions(cursor)
            detail = qmodel.get_question_detail(question_id)
            if not detail:
                flash("題目資料異常，請重新開始測驗。", "danger")
                return redirect(url_for("main.index"))

            is_correct = selected_option_index == detail.get("correct_option_index", -1)

            # update session counters
            sessions_model = Sessions(cursor)
            if is_correct:
                cursor.execute(
                    "UPDATE sessions SET questions_correct = questions_correct + 1 WHERE session_id = ?",
                    (session_id,),
                )
            else:
                cursor.execute(
                    "UPDATE sessions SET questions_incorrect = questions_incorrect + 1 WHERE session_id = ?",
                    (session_id,),
                )

            # store per-answer attempt (creates table if missing)
            attempts = Attempts(cursor)
            attempts.ensure_schema()
            attempts.record_answer(
                session_id=session_id,
                question_id=int(question_id) if str(question_id).isdigit() else question_id,
                selected_answer=selected_letter,
                is_correct=is_correct,
            )
    except Exception:
        logger.exception("Failed to record answer")
        flash("儲存答案失敗，請稍後重試。", "danger")
        return redirect(url_for("main.exam"))

    session["current_index"] = current_index + 1
    return redirect(url_for("main.exam"))


@main.route("/result", methods=["GET"])
def result():
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    db_path = os.path.join(project_root, "data", "questions.db")

    session_id = session.get("session_id")
    if not session_id:
        flash("請先啟動測驗。", "warning")
        return redirect(url_for("main.index"))

    try:
        from app.models.databaseConnection import DatabaseConnection
        with DatabaseConnection(db_path) as cursor:
            cursor.execute(
                "SELECT questions_correct, questions_incorrect FROM sessions WHERE session_id = ?",
                (session_id,),
            )
            row = cursor.fetchone()
    except Exception:
        logger.exception("Failed to load result")
        flash("無法載入結果，請稍後重試。", "danger")
        return redirect(url_for("main.index"))

    correct = row[0] if row else 0
    incorrect = row[1] if row else 0
    total = correct + incorrect

    return render_template(
        "result.html",
        title="HAM Radio Practice - Result",
        session_id=session_id,
        correct=correct,
        incorrect=incorrect,
        total=total,
    )
