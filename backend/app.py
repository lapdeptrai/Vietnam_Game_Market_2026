from flask import Flask, send_from_directory
from pathlib import Path
from datetime import timedelta

from auth import auth_bp
from games import games_bp


app = Flask(__name__)

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

# Session configuration
app.config["SECRET_KEY"] = "game-market-dev-secret-change-later"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)
app.config["SESSION_REFRESH_EACH_REQUEST"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.register_blueprint(auth_bp)
app.register_blueprint(games_bp)

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
