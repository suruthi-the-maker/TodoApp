from contextlib import contextmanager
from flask import Flask, jsonify, render_template, request
import sqlite3
from pathlib import Path
from datetime import datetime

app = Flask(__name__)
DB = Path(__file__).with_name("todo.db")

@contextmanager
def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        with c:
            yield c
    finally:
        c.close()

def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS categories(
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE)""")
        c.execute("""CREATE TABLE IF NOT EXISTS tasks(
            task_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, description TEXT DEFAULT '',
            category_id INTEGER, status TEXT NOT NULL DEFAULT 'Pending'
            CHECK(status IN ('Pending','Completed')), created_at TEXT NOT NULL,
            FOREIGN KEY(category_id) REFERENCES categories(category_id)
            ON DELETE SET NULL)""")

init_db()

@app.get("/")
def home(): return render_template("index.html")

@app.get("/api/categories")
def categories():
    with db() as c:
        rows=c.execute("SELECT category_id,name FROM categories ORDER BY name").fetchall()
    return jsonify([dict(x) for x in rows])

@app.post("/api/categories")
def add_category():
    name=(request.json or {}).get("name","").strip()
    if not name: return jsonify(error="Enter a category name."),400
    try:
        with db() as c: cur=c.execute("INSERT INTO categories(name) VALUES(?)",(name,))
        return jsonify(category_id=cur.lastrowid,name=name),201
    except sqlite3.IntegrityError: return jsonify(error="Category already exists."),409

@app.delete("/api/categories/<int:cid>")
def remove_category(cid):
    with db() as c: cur=c.execute("DELETE FROM categories WHERE category_id=?",(cid,))
    return (jsonify(message="Deleted."),200) if cur.rowcount else (jsonify(error="Not found."),404)

@app.get("/api/tasks")
def tasks():
    status=request.args.get("status","all"); category=request.args.get("category","all")
    search=request.args.get("search","").strip()
    q="""SELECT t.*,c.name category FROM tasks t LEFT JOIN categories c
         ON c.category_id=t.category_id WHERE 1=1"""
    args=[]
    if status in ("Pending","Completed"): q+=" AND t.status=?"; args.append(status)
    if category!="all":
        try: q+=" AND t.category_id=?"; args.append(int(category))
        except ValueError: return jsonify(error="Invalid category."),400
    if search: q+=" AND (t.title LIKE ? OR t.description LIKE ?)"; args += [f"%{search}%",f"%{search}%"]
    q+=" ORDER BY t.task_id DESC"
    with db() as c: rows=c.execute(q,args).fetchall()
    return jsonify([dict(x) for x in rows])

@app.post("/api/tasks")
def add_task():
    d=request.json or {}; title=d.get("title","").strip()
    if not title: return jsonify(error="Task title is required."),400
    cid=d.get("category_id") or None
    try:
        with db() as c:
            cur=c.execute("INSERT INTO tasks(title,description,category_id,created_at) VALUES(?,?,?,?)",
                (title,d.get("description","").strip(),cid,datetime.now().isoformat(timespec="seconds")))
        return jsonify(task_id=cur.lastrowid),201
    except sqlite3.IntegrityError: return jsonify(error="Invalid category."),400

@app.put("/api/tasks/<int:tid>")
def edit_task(tid):
    d=request.json or {}; title=d.get("title","").strip()
    if not title: return jsonify(error="Task title is required."),400
    try:
        with db() as c:
            cur=c.execute("UPDATE tasks SET title=?,description=?,category_id=? WHERE task_id=?",
                (title,d.get("description","").strip(),d.get("category_id") or None,tid))
        return (jsonify(message="Updated."),200) if cur.rowcount else (jsonify(error="Not found."),404)
    except sqlite3.IntegrityError: return jsonify(error="Invalid category."),400

@app.patch("/api/tasks/<int:tid>/complete")
def complete(tid):
    with db() as c: cur=c.execute("UPDATE tasks SET status='Completed' WHERE task_id=?",(tid,))
    return (jsonify(message="Completed."),200) if cur.rowcount else (jsonify(error="Not found."),404)

@app.delete("/api/tasks/<int:tid>")
def delete_task(tid):
    with db() as c: cur=c.execute("DELETE FROM tasks WHERE task_id=?",(tid,))
    return (jsonify(message="Deleted."),200) if cur.rowcount else (jsonify(error="Not found."),404)

@app.get("/api/stats")
def stats():
    with db() as c:
        total=c.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        pending=c.execute("SELECT COUNT(*) FROM tasks WHERE status='Pending'").fetchone()[0]
        done=c.execute("SELECT COUNT(*) FROM tasks WHERE status='Completed'").fetchone()[0]
        cats=c.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    return jsonify(total=total,pending=pending,completed=done,categories=cats)

if __name__=="__main__":
    app.run()
