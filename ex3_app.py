
import os
import sqlite3
from flask import Flask, request, redirect, url_for, render_template_string, flash, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret_key_here"

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db():
    conn = sqlite3.connect("profiles.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                display_name TEXT NOT NULL,
                image_filename TEXT DEFAULT 'default.png'
            )
        """)
        existing = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if existing == 0:
            conn.execute("INSERT INTO users (display_name) VALUES ('Student User')")
        conn.commit()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

DASHBOARD_TEMPLATE = """
<!DOCTYPE html><html><body>
<h2>Dashboard</h2>
<img src="{{ url_for('static', filename='uploads/' + user['image_filename']) }}" width="100"><br>
<p>Name: {{ user['display_name'] }}</p>
<form method="POST" action="/update" enctype="multipart/form-data">
  <input type="text" name="display_name" value="{{ user['display_name'] }}"><br><br>
  <input type="file" name="profile_image"><br><br>
  <button type="submit">Update Profile</button>
</form>
{% with messages = get_flashed_messages() %}
  {% if messages %}<p style="color:green">{{ messages[0] }}</p>{% endif %}
{% endwith %}
</body></html>
"""

@app.route("/")
def dashboard():
    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE id = 1").fetchone()
    return render_template_string(DASHBOARD_TEMPLATE, user=user)

@app.route("/update", methods=["POST"])
def update_profile():
    display_name = request.form.get("display_name", "").strip()
    file = request.files.get("profile_image")
    image_filename = None

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(UPLOAD_FOLDER, filename))
        image_filename = filename

    with get_db() as conn:
        if image_filename:
            conn.execute(
                "UPDATE users SET display_name = ?, image_filename = ? WHERE id = 1",
                (display_name, image_filename)
            )
        else:
            conn.execute(
                "UPDATE users SET display_name = ? WHERE id = 1",
                (display_name,)
            )
        conn.commit()

    flash("Profile updated successfully!")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
