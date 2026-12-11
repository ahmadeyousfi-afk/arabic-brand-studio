"""Accounting portal starter: Flask + SQLite (swap for PostgreSQL in production).
Admin login + capability links for cash-advance holders, expenses with receipts, parent/child rule
(totals count only parent rows), activity log, backup download.
Run:  ADMIN_PASSWORD=change-me SECRET_KEY=$(python -c "import secrets;print(secrets.token_hex(32))") python app.py
"""
import io, os, secrets, sqlite3, time, zipfile
from datetime import date
from flask import (Flask, abort, flash, g, redirect, render_template, request, send_file, session, url_for)
from werkzeug.utils import secure_filename

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(BASE, "portal.db"))
UPLOADS = os.environ.get("UPLOADS", os.path.join(BASE, "uploads"))
CATEGORIES = ["مصاريف الإدارة", "رواتب", "نقل", "ضيافة", "وقود", "سكن", "أخرى"]
ALLOWED = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}

# Numbered, append-only migrations (each runs once). Never edit an old one: add a new one.
MIGRATIONS = [
    """CREATE TABLE expenses (id INTEGER PRIMARY KEY, day TEXT NOT NULL, amount REAL NOT NULL, category TEXT NOT NULL,
       description TEXT, section TEXT NOT NULL DEFAULT 'general', parent_id INTEGER REFERENCES expenses(id),
       advance_id INTEGER, doc TEXT, actor TEXT, created_at REAL)""",
    """CREATE TABLE advances (id INTEGER PRIMARY KEY, person TEXT NOT NULL, amount REAL NOT NULL, token TEXT UNIQUE NOT NULL,
       source_type TEXT NOT NULL DEFAULT 'bank', settled INTEGER NOT NULL DEFAULT 0, created_at REAL)""",
    "CREATE TABLE activity (id INTEGER PRIMARY KEY, at REAL, actor TEXT, action TEXT, detail TEXT)",
]

app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32), MAX_CONTENT_LENGTH=12 * 1024 * 1024)
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH); g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d: d.close()

def migrate():
    c = sqlite3.connect(DB_PATH); c.execute("CREATE TABLE IF NOT EXISTS schema_version (v INTEGER)")
    cur = (c.execute("SELECT MAX(v) FROM schema_version").fetchone()[0] or 0)
    for i, sql in enumerate(MIGRATIONS, 1):
        if i > cur: c.execute(sql); c.execute("INSERT INTO schema_version VALUES (?)", (i,))
    c.commit(); c.close(); os.makedirs(UPLOADS, exist_ok=True)

def log(actor, action, detail=""):
    db().execute("INSERT INTO activity (at, actor, action, detail) VALUES (?,?,?,?)", (time.time(), actor, action, detail)); db().commit()

def csrf():
    session.setdefault("csrf", secrets.token_hex(16)); return session["csrf"]
app.jinja_env.globals["csrf"] = csrf; app.jinja_env.globals["categories"] = CATEGORIES

@app.before_request
def csrf_check():
    if request.method == "POST" and not secrets.compare_digest(request.form.get("csrf", ""), session.get("csrf", "x")):
        abort(400, "bad csrf")

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def w(*a, **k):
        if not session.get("admin"): return redirect(url_for("login"))
        return f(*a, **k)
    return w

def save_doc(file):
    if not file or not file.filename: return None
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED: abort(400, "unsupported file type")
    name = f"{int(time.time())}_{secrets.token_hex(3)}_{secure_filename(file.filename) or 'doc' + ext}"
    file.save(os.path.join(UPLOADS, name)); return name

# ---------------- admin ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if ADMIN_PASSWORD and secrets.compare_digest(request.form.get("password", ""), ADMIN_PASSWORD):
            session["admin"] = True; return redirect(url_for("dashboard"))
        flash("كلمة المرور غير صحيحة")
    return render_template("login.html")

@app.route("/")
@admin_required
def dashboard():
    d = db()
    no_doc = d.execute("SELECT COUNT(*) FROM expenses WHERE doc IS NULL AND parent_id IS NULL").fetchone()[0]
    open_adv = d.execute("SELECT COUNT(*) FROM advances WHERE settled=0").fetchone()[0]
    return render_template("dashboard.html", no_doc=no_doc, open_adv=open_adv,
                           total=totals(d)["all"], recent=d.execute("SELECT * FROM activity ORDER BY id DESC LIMIT 10").fetchall())

def totals(d, section=None):
    """THE rule: only parent rows (parent_id IS NULL) count. Child rows are breakdowns of a parent."""
    q = "SELECT category, SUM(amount) s FROM expenses WHERE parent_id IS NULL" + (" AND section=?" if section else "") + " GROUP BY category"
    rows = d.execute(q, (section,) if section else ()).fetchall()
    out = {r["category"]: r["s"] for r in rows}; out["all"] = sum(out.values()); return out

@app.route("/expenses")
@admin_required
def expenses():
    sec = request.args.get("section") or None
    q = "SELECT * FROM expenses" + (" WHERE section=?" if sec else "") + " ORDER BY day DESC, id DESC"
    rows = db().execute(q, (sec,) if sec else ()).fetchall()
    return render_template("expenses.html", rows=rows, t=totals(db(), sec), sec=sec)

@app.route("/expenses/add", methods=["GET", "POST"])
@admin_required
def expense_add():
    if request.method == "POST":
        f = request.form
        try: amount = float(f["amount"]); assert amount > 0 and amount == amount and amount < 1e9
        except Exception: flash("المبلغ غير صحيح"); return redirect(url_for("expense_add"))
        parent = f.get("parent_id") or None
        db().execute("INSERT INTO expenses (day, amount, category, description, section, parent_id, doc, actor, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                     (f.get("day") or date.today().isoformat(), amount, f["category"], f.get("description", ""), f.get("section", "general"),
                      parent, save_doc(request.files.get("doc")), "admin", time.time()))
        db().commit(); log("admin", "expense.add", f"{amount} {f['category']}"); flash("تم الحفظ"); return redirect(url_for("expenses"))
    return render_template("expense_form.html", today=date.today().isoformat())

@app.route("/advances", methods=["GET", "POST"])
@admin_required
def advances():
    if request.method == "POST":
        tok = secrets.token_urlsafe(24)
        db().execute("INSERT INTO advances (person, amount, token, source_type, created_at) VALUES (?,?,?,?,?)",
                     (request.form["person"], float(request.form["amount"]), tok, request.form.get("source_type", "bank"), time.time()))
        db().commit(); log("admin", "advance.create", request.form["person"]); return redirect(url_for("advances"))
    rows = db().execute("""SELECT a.*, COALESCE((SELECT SUM(amount) FROM expenses e WHERE e.advance_id=a.id AND e.parent_id IS NULL),0) spent
                           FROM advances a ORDER BY id DESC""").fetchall()
    return render_template("advances.html", rows=rows)

@app.route("/advances/<int:aid>/settle", methods=["POST"])
@admin_required
def settle(aid):
    db().execute("UPDATE advances SET settled=1 WHERE id=?", (aid,)); db().commit(); log("admin", "advance.settle", str(aid)); return redirect(url_for("advances"))

@app.route("/backup")
@admin_required
def backup():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(DB_PATH, "portal.db")
        for n in os.listdir(UPLOADS): z.write(os.path.join(UPLOADS, n), f"uploads/{n}")
    buf.seek(0); log("admin", "backup.download"); return send_file(buf, as_attachment=True, download_name="backup.zip")

@app.route("/doc/<name>")
@admin_required
def doc(name):
    return send_file(os.path.join(UPLOADS, secure_filename(name)))

# ---------------- capability link for an advance holder ----------------
def adv_by_token(tok):
    a = db().execute("SELECT * FROM advances WHERE token=?", (tok,)).fetchone()
    if not a: abort(404)
    return a

@app.route("/c/<tok>", methods=["GET", "POST"])
def holder(tok):
    a = adv_by_token(tok)
    if request.method == "POST":
        if a["settled"]: abort(403)
        try: amount = float(request.form["amount"]); assert 0 < amount < 1e9
        except Exception: flash("المبلغ غير صحيح"); return redirect(request.url)
        db().execute("INSERT INTO expenses (day, amount, category, description, section, advance_id, doc, actor, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
                     (request.form.get("day") or date.today().isoformat(), amount, request.form["category"], request.form.get("description", ""),
                      f"adv:{a['id']}", a["id"], save_doc(request.files.get("doc")), a["person"], time.time()))
        db().commit(); log(a["person"], "advance.expense", str(amount)); flash("تم تسجيل المصروف"); return redirect(request.url)
    rows = db().execute("SELECT * FROM expenses WHERE advance_id=? ORDER BY id DESC", (a["id"],)).fetchall()
    spent = sum(r["amount"] for r in rows if r["parent_id"] is None)
    return render_template("holder.html", a=a, rows=rows, remaining=a["amount"] - spent, today=date.today().isoformat())

@app.route("/c/<tok>/delete/<int:eid>", methods=["POST"])
def holder_delete(tok, eid):
    a = adv_by_token(tok)
    if a["settled"]: abort(403)           # no deletes after settlement
    db().execute("DELETE FROM expenses WHERE id=? AND advance_id=?", (eid, a["id"])); db().commit(); log(a["person"], "advance.expense.delete", str(eid))
    return redirect(url_for("holder", tok=tok))

if __name__ == "__main__":
    migrate(); app.run(debug=False, port=int(os.environ.get("PORT", 5000)))
