import os
from flask import Flask


def create_app():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.join(current_dir, 'templates')
    project_root = os.path.dirname(current_dir)
    static_dir = os.path.join(project_root, 'static')
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir, static_url_path='/static')
    app.config["SECRET_KEY"] = "dev-secret-key"

    # 註冊 routes blueprint
    from app.models.routes import main
    app.register_blueprint(main)

    return app
