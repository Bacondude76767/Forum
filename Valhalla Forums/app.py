from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

def get_db():
    conn = sqlite3.connect("forum.db")
    conn.row_factory = sqlite3.Row
    return conn

# create tables
def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER,
        content TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# pages
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create")
def create_page():
    return render_template("create.html")

@app.route("/post")
def post_page():
    return render_template("post.html")

# API
@app.route("/posts")
def get_posts():
    conn = get_db()
    posts = conn.execute("SELECT * FROM posts").fetchall()
    conn.close()
    return jsonify([dict(p) for p in posts])

@app.route("/post/<int:post_id>")
def get_post(post_id):
    conn = get_db()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    comments = conn.execute("SELECT * FROM comments WHERE post_id = ?", (post_id,)).fetchall()
    conn.close()

    return jsonify({
        "id": post["id"],
        "title": post["title"],
        "content": post["content"],
        "comments": [dict(c) for c in comments]
    })

@app.route("/create", methods=["POST"])
def create_post():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO posts (title, content) VALUES (?, ?)",
        (data["title"], data["content"])
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})

@app.route("/comment", methods=["POST"])
def add_comment():
    data = request.json
    conn = get_db()
    conn.execute(
        "INSERT INTO comments (post_id, content) VALUES (?, ?)",
        (data["post_id"], data["content"])
    )
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True)