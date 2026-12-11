import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
# セッション（ログイン状態の保持）用の秘密鍵（学習用。本番では環境変数などに変更します）
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

# ログイン情報（環境変数で上書き可能。未設定時は学習用の初期値を使用）
DEMO_USER = os.environ.get("APP_USER", "admin")
DEMO_PASS = os.environ.get("APP_PASS", "pass1234")

DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")


def get_db_connection():
    """SQLiteデータベースへの接続を開く"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """名前とメールアドレスを保存するテーブルを作成する"""
    conn = get_db_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def login_required(view_func):
    """ログインしていない人をログイン画面へ案内するデコレータ"""
    @wraps(view_func)
    def wrapped_view(**kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view_func(**kwargs)
    return wrapped_view


@app.route("/login", methods=["GET", "POST"])
def login():
    """ログイン画面の表示と認証処理"""
    if session.get("logged_in"):
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == DEMO_USER and password == DEMO_PASS:
            session["logged_in"] = True
            session["username"] = username
            return redirect(url_for("index"))
        else:
            flash("IDまたはパスワードが違います。")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """ログアウト処理"""
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
@login_required
def index():
    """名前とメールアドレスの登録・一覧表示画面"""
    conn = get_db_connection()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not email:
            flash("名前とメールアドレスの両方を入力してください。")
        else:
            conn.execute(
                "INSERT INTO contacts (name, email) VALUES (?, ?)",
                (name, email),
            )
            conn.commit()
            flash("登録しました。")
            conn.close()
            return redirect(url_for("index"))

    rows = conn.execute(
        "SELECT id, name, email, created_at FROM contacts ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", contacts=rows, username=session.get("username"))


# Gunicorn などの本番サーバーから起動された場合でもテーブルを作成する
init_db()


if __name__ == "__main__":
    # WSL2からWindows側のブラウザでも開きやすいよう 0.0.0.0 で起動
    app.run(host="0.0.0.0", port=5000, debug=True)
