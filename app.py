import os
from flask import Flask, render_template
from app.models.databaseConnection import DatabaseConnection
from app.models.questions import Questions
from app.models.sessions import Sessions
import logging

# 設定 logging：確保程式啟動時能看見 session_id。
logging.basicConfig(level=logging.INFO)


# 自動取得目前 app.py 所在的資料夾絕對路徑

current_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(current_dir, 'app', 'templates')

# 強制指定正確的 templates 路徑
app = Flask(__name__, template_folder=template_dir)


# Debug: avoid failing if template folder differs; Flask will still locate templates.



@app.route('/')

def index():
    # Resolve DB path relative to project root (where app.py is located)
    project_root = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(project_root, 'data', 'questions.db')

    with DatabaseConnection(db_path) as cursor:
        model = Questions(cursor)
        rows = model.get_question_set()

    # Template expects `questions` when available.
    # If rows are tuples, the template will not have `.items()`; keep behavior unchanged for now.
    return render_template("index.html", title="HAM Radio Practice", questions=rows)

@app.route('/start-session')
def start_session():
    # Resolve DB path relative to project root (where app.py is located)
    project_root = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(project_root, 'data', 'questions.db')

    with DatabaseConnection(db_path) as cursor:
        session_id = Sessions(cursor).create_session()

    return {"session_id": session_id}


if __name__ == '__main__':
    # Flask debug 模式會有熱重載；避免重複建立 session。
    # 只有在真正的主 process 才啟動 session。
    if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        try:
            session_payload = start_session()
            logging.getLogger(__name__).info(
                "Auto started session_id=%s",
                session_payload.get("session_id"),
            )
        except Exception:
            logging.getLogger(__name__).exception("Failed to auto start session")

    app.run(debug=True)


