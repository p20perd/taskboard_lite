from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path

from .auth import create_token, require_auth
from .cache import SimpleTTLCache
from .db import DB_PATH, get_connection, init_db, row_to_dict

VALID_STATUSES = {"todo", "in_progress", "done"}


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY="dev-secret-change-me",
        DATABASE=DB_PATH,
    )
    if test_config:
        app.config.update(test_config)
    CORS(app)
    cache = SimpleTTLCache(ttl_seconds=30)

    db_path = Path(app.config["DATABASE"])
    init_db(db_path)

    def conn():
        return get_connection(db_path)

    def invalidate_board_cache(board_id=None, user_id=None):
        if board_id is not None:
            cache.invalidate_prefix(f"board:{board_id}")
        if user_id is not None:
            cache.invalidate_prefix(f"boards:{user_id}")

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/auth/register")
    def register():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        if len(username) < 3 or len(password) < 4:
            return jsonify({"error": "Username >= 3 chars and password >= 4 chars required"}), 400
        try:
            with conn() as c:
                cur = c.execute(
                    "INSERT INTO users(username, password_hash) VALUES (?, ?)",
                    (username, generate_password_hash(password)),
                )
                user_id = cur.lastrowid
        except Exception:
            return jsonify({"error": "Username already exists"}), 409
        return jsonify({"token": create_token(user_id, username), "username": username}), 201

    @app.post("/api/auth/login")
    def login():
        data = request.get_json(silent=True) or {}
        username = (data.get("username") or "").strip()
        password = data.get("password") or ""
        with conn() as c:
            user = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Wrong username or password"}), 401
        return jsonify({"token": create_token(user["id"], username), "username": username})

    @app.get("/api/boards")
    @require_auth
    def list_boards():
        key = f"boards:{request.user['id']}"
        cached = cache.get(key)
        if cached is not None:
            return jsonify({"items": cached, "cached": True})
        with conn() as c:
            rows = c.execute(
                "SELECT * FROM boards WHERE user_id=? ORDER BY created_at DESC",
                (request.user["id"],),
            ).fetchall()
        boards = [row_to_dict(r) for r in rows]
        cache.set(key, boards)
        return jsonify({"items": boards, "cached": False})

    @app.post("/api/boards")
    @require_auth
    def create_board():
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        description = (data.get("description") or "").strip()
        if not title:
            return jsonify({"error": "Board title is required"}), 400
        with conn() as c:
            cur = c.execute(
                "INSERT INTO boards(user_id, title, description) VALUES (?, ?, ?)",
                (request.user["id"], title, description),
            )
            board_id = cur.lastrowid
        invalidate_board_cache(user_id=request.user["id"])
        return jsonify({"id": board_id, "title": title, "description": description}), 201

    @app.get("/api/boards/<int:board_id>")
    @require_auth
    def get_board(board_id):
        key = f"board:{board_id}:user:{request.user['id']}"
        cached = cache.get(key)
        if cached is not None:
            return jsonify({**cached, "cached": True})
        with conn() as c:
            board = c.execute(
                "SELECT * FROM boards WHERE id=? AND user_id=?",
                (board_id, request.user["id"]),
            ).fetchone()
            if not board:
                return jsonify({"error": "Board not found"}), 404
            tasks = c.execute(
                "SELECT * FROM tasks WHERE board_id=? ORDER BY status, position, id",
                (board_id,),
            ).fetchall()
        payload = {"board": row_to_dict(board), "tasks": [row_to_dict(t) for t in tasks]}
        cache.set(key, payload)
        return jsonify({**payload, "cached": False})

    @app.put("/api/boards/<int:board_id>")
    @require_auth
    def update_board(board_id):
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        description = (data.get("description") or "").strip()
        if not title:
            return jsonify({"error": "Board title is required"}), 400
        with conn() as c:
            result = c.execute(
                "UPDATE boards SET title=?, description=? WHERE id=? AND user_id=?",
                (title, description, board_id, request.user["id"]),
            )
        if result.rowcount == 0:
            return jsonify({"error": "Board not found"}), 404
        invalidate_board_cache(board_id, request.user["id"])
        return jsonify({"id": board_id, "title": title, "description": description})

    @app.delete("/api/boards/<int:board_id>")
    @require_auth
    def delete_board(board_id):
        with conn() as c:
            result = c.execute(
                "DELETE FROM boards WHERE id=? AND user_id=?",
                (board_id, request.user["id"]),
            )
        if result.rowcount == 0:
            return jsonify({"error": "Board not found"}), 404
        invalidate_board_cache(board_id, request.user["id"])
        return jsonify({"deleted": True})

    @app.post("/api/boards/<int:board_id>/tasks")
    @require_auth
    def create_task(board_id):
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        description = (data.get("description") or "").strip()
        status = data.get("status") or "todo"
        priority = int(data.get("priority") or 2)
        if not title or status not in VALID_STATUSES or priority not in (1, 2, 3):
            return jsonify({"error": "Invalid task data"}), 400
        with conn() as c:
            board = c.execute("SELECT id FROM boards WHERE id=? AND user_id=?", (board_id, request.user["id"])).fetchone()
            if not board:
                return jsonify({"error": "Board not found"}), 404
            max_pos = c.execute("SELECT COALESCE(MAX(position), 0) AS pos FROM tasks WHERE board_id=? AND status=?", (board_id, status)).fetchone()["pos"]
            cur = c.execute(
                "INSERT INTO tasks(board_id, title, description, status, priority, position) VALUES (?, ?, ?, ?, ?, ?)",
                (board_id, title, description, status, priority, max_pos + 1),
            )
            task_id = cur.lastrowid
        invalidate_board_cache(board_id, request.user["id"])
        return jsonify({"id": task_id, "board_id": board_id, "title": title, "description": description, "status": status, "priority": priority}), 201

    @app.put("/api/tasks/<int:task_id>")
    @require_auth
    def update_task(task_id):
        data = request.get_json(silent=True) or {}
        title = (data.get("title") or "").strip()
        description = (data.get("description") or "").strip()
        status = data.get("status") or "todo"
        priority = int(data.get("priority") or 2)
        if not title or status not in VALID_STATUSES or priority not in (1, 2, 3):
            return jsonify({"error": "Invalid task data"}), 400
        with conn() as c:
            task = c.execute(
                """SELECT tasks.*, boards.user_id FROM tasks
                       JOIN boards ON boards.id = tasks.board_id
                     WHERE tasks.id=? AND boards.user_id=?""",
                (task_id, request.user["id"]),
            ).fetchone()
            if not task:
                return jsonify({"error": "Task not found"}), 404
            c.execute(
                "UPDATE tasks SET title=?, description=?, status=?, priority=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
                (title, description, status, priority, task_id),
            )
        invalidate_board_cache(task["board_id"], request.user["id"])
        return jsonify({"id": task_id, "title": title, "description": description, "status": status, "priority": priority})

    @app.patch("/api/tasks/<int:task_id>/move")
    @require_auth
    def move_task(task_id):
        data = request.get_json(silent=True) or {}
        status = data.get("status")
        if status not in VALID_STATUSES:
            return jsonify({"error": "Invalid status"}), 400
        with conn() as c:
            task = c.execute(
                """SELECT tasks.*, boards.user_id FROM tasks
                       JOIN boards ON boards.id = tasks.board_id
                     WHERE tasks.id=? AND boards.user_id=?""",
                (task_id, request.user["id"]),
            ).fetchone()
            if not task:
                return jsonify({"error": "Task not found"}), 404
            c.execute("UPDATE tasks SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?", (status, task_id))
        invalidate_board_cache(task["board_id"], request.user["id"])
        return jsonify({"id": task_id, "status": status})

    @app.delete("/api/tasks/<int:task_id>")
    @require_auth
    def delete_task(task_id):
        with conn() as c:
            task = c.execute(
                """SELECT tasks.*, boards.user_id FROM tasks
                       JOIN boards ON boards.id = tasks.board_id
                     WHERE tasks.id=? AND boards.user_id=?""",
                (task_id, request.user["id"]),
            ).fetchone()
            if not task:
                return jsonify({"error": "Task not found"}), 404
            c.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        invalidate_board_cache(task["board_id"], request.user["id"])
        return jsonify({"deleted": True})

    @app.get("/api/boards/<int:board_id>/stats")
    @require_auth
    def board_stats(board_id):
        with conn() as c:
            board = c.execute("SELECT id FROM boards WHERE id=? AND user_id=?", (board_id, request.user["id"])).fetchone()
            if not board:
                return jsonify({"error": "Board not found"}), 404
            rows = c.execute("SELECT status, COUNT(*) AS total FROM tasks WHERE board_id=? GROUP BY status", (board_id,)).fetchall()
        counts = {"todo": 0, "in_progress": 0, "done": 0}
        for r in rows:
            counts[r["status"]] = r["total"]
        counts["total"] = sum(counts.values())
        return jsonify(counts)

    return app
