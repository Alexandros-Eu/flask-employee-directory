import os
import socket
from flask import Flask, jsonify, redirect, render_template_string, request, url_for
import pymysql

app = Flask(__name__)
HOSTNAME = socket.gethostname()


def get_db_connection():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER", "db_user"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "appDB"),
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=3,
    )


HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Employee Directory</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f4f6f8; margin: 2rem; color: #222; }
    .card { max-width: 600px; margin: 0 auto; background: #fff; padding: 1.5rem 2rem;
            border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.08); }
    h1 { margin-top: 0; font-size: 1.5rem; }
    .meta { display: flex; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 1.25rem; }
    .badge { padding: 0.25rem 0.65rem; border-radius: 999px; font-size: 0.85rem; font-weight: 600; }
    .host { background: #e7f1ff; color: #0a58ca; }
    .ok { background: #d1e7dd; color: #0f5132; }
    .err { background: #f8d7da; color: #842029; }
    table { width: 100%; border-collapse: collapse; margin: 1rem 0; }
    th, td { text-align: left; padding: 0.5rem; border-bottom: 1px solid #e5e7eb; }
    form { display: flex; gap: 0.5rem; margin-top: 1rem; }
    input[type="text"] { flex: 1; padding: 0.5rem; border: 1px solid #ccc; border-radius: 6px; }
    button { padding: 0.5rem 1rem; border: 0; border-radius: 6px; background: #0d6efd;
             color: #fff; cursor: pointer; font-weight: 600; }
    .error-box { background: #f8d7da; color: #842029; padding: 0.75rem; border-radius: 6px; }
    .links { margin-top: 1.25rem; font-size: 0.85rem; }
    .links a { color: #0a58ca; margin-right: 1rem; }
  </style>
</head>
<body>
  <div class="card">
    <h1>Employee Directory</h1>
    <div class="meta">
      <span class="badge host">Served by: {{ hostname }}</span>
      {% if db_error %}
        <span class="badge err">DB: Offline</span>
      {% else %}
        <span class="badge ok">DB: Connected</span>
      {% endif %}
    </div>

    {% if db_error %}
      <div class="error-box">Database error: {{ db_error }}</div>
    {% else %}
      <table>
        <thead>
          <tr><th>ID</th><th>Name</th></tr>
        </thead>
        <tbody>
          {% for emp in employees %}
            <tr><td>{{ emp.id }}</td><td>{{ emp.name }}</td></tr>
          {% else %}
            <tr><td colspan="2">No employees yet. Add one below!</td></tr>
          {% endfor %}
        </tbody>
      </table>

      <form method="post" action="{{ url_for('employees') }}">
        <input type="text" name="name" placeholder="Add employee name..." required>
        <button type="submit">Add</button>
      </form>
    {% endif %}

    <div class="links">
      <a href="/health">/health</a>
      <a href="/employees">/employees (JSON)</a>
    </div>
  </div>
</body>
</html>
"""


@app.route("/")
def index():
    employees = []
    db_error = None
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM employees ORDER BY id")
            employees = cursor.fetchall()
    except Exception as exc:
        db_error = str(exc)
    finally:
        if conn:
            conn.close()

    return render_template_string(
        HTML_TEMPLATE,
        hostname=HOSTNAME,
        employees=employees,
        db_error=db_error,
    )


@app.route("/employees", methods=["GET", "POST"])
def employees():
    if request.method == "POST":
        if request.is_json:
            name = (request.get_json(silent=True) or {}).get("name", "").strip()
        else:
            name = request.form.get("name", "").strip()

        if not name:
            return (jsonify({"error": "name is required"}), 400) if request.is_json else redirect(url_for("index"))

        conn = None
        try:
            conn = get_db_connection()
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO employees (name) VALUES (%s)", (name,))
            conn.commit()
        finally:
            if conn:
                conn.close()

        if request.is_json:
            return jsonify({"status": "created", "name": name, "host": HOSTNAME}), 201
        return redirect(url_for("index"))

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM employees ORDER BY id")
            rows = cursor.fetchall()
        return jsonify({"host": HOSTNAME, "employees": rows})
    except Exception as exc:
        return jsonify({"host": HOSTNAME, "error": str(exc)}), 500
    finally:
        if conn:
            conn.close()


@app.route("/health")
def health():
    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
        return jsonify({"status": "ok", "host": HOSTNAME, "database": "connected"}), 200
    except Exception as exc:
        return jsonify({"status": "error", "host": HOSTNAME, "database": str(exc)}), 503
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)
