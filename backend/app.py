from pathlib import Path

from flask import Flask

from backend.api.routes import api

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


def create_app():
    # static_url_path="" để /css/theme.css, /js/main.js trỏ thẳng vào thư mục frontend
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    app.register_blueprint(api)

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    return app
