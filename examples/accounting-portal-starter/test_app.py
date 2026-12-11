"""Smoke test: python test_app.py  (uses a temporary database)"""
import os, tempfile, re
t = tempfile.mkdtemp(); os.environ.update(DB_PATH=os.path.join(t, "t.db"), UPLOADS=os.path.join(t, "up"), ADMIN_PASSWORD="pw", SECRET_KEY="k")
import app as A
A.migrate(); c = A.app.test_client()
def tok(html): return re.search(r'name="csrf" value="([^"]+)"', html).group(1)
r = c.get("/login"); assert r.status_code == 200
r = c.post("/login", data={"password": "pw", "csrf": tok(r.get_data(as_text=True))}); assert r.status_code == 302
t1 = tok(c.get("/expenses/add").get_data(as_text=True))
c.post("/expenses/add", data={"amount": "100", "category": "نقل", "section": "general", "csrf": t1})
c.post("/expenses/add", data={"amount": "40", "category": "نقل", "section": "general", "parent_id": "1", "csrf": t1})   # breakdown of #1
assert "100.00" in c.get("/expenses").get_data(as_text=True)
with A.app.app_context():
    assert abs(A.totals(A.db())["all"] - 100.0) < 1e-9, "child rows must not be double counted"
r = c.post("/advances", data={"person": "Sam", "amount": "500", "csrf": t1}); assert r.status_code == 302
with A.app.app_context(): token = A.db().execute("SELECT token FROM advances").fetchone()[0]
c2 = A.app.test_client(); page = c2.get(f"/c/{token}"); assert page.status_code == 200
c2.post(f"/c/{token}", data={"amount": "120", "category": "وقود", "csrf": tok(page.get_data(as_text=True))})
assert "380.00" in c2.get(f"/c/{token}").get_data(as_text=True)
assert c2.get("/expenses").status_code == 302            # holder cannot reach admin pages
assert c.get("/backup").status_code == 200
print("OK: all checks passed")
