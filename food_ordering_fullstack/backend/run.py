from flask import Flask, send_from_directory
from pathlib import Path
from app.db import init_db
from app.routes import api

ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"

def create_app():
    app = Flask(__name__)
    app.register_blueprint(api)
    init_db()

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND, "index.html")

    @app.get("/<path:filename>")
    def frontend_files(filename):
        return send_from_directory(FRONTEND, filename)

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
