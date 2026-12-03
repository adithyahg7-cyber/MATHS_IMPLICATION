from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date, datetime
import json
from pathlib import Path
import discrete as dm

app = Flask(__name__)
app.secret_key = "replace-this-with-a-random-secret-key"
DB_PATH = Path(__file__).with_name("library.db")

LOAN_PERIOD_DAYS = 14
FINE_PER_DAY = 5

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def parse_day(value):
    return datetime.strptime(value, "%Y-%m-%d").date()

def fine_details(issue_date, return_date):
    start = parse_day(issue_date) if isinstance(issue_date, str) else issue_date
    end = parse_day(return_date) if isinstance(return_date, str) else return_date
    borrowed_days = max(0, (end - start).days)
    overdue_days = max(0, borrowed_days - LOAN_PERIOD_DAYS)
    return borrowed_days, overdue_days, overdue_days * FINE_PER_DAY

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            genres TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS books (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT NOT NULL,
            total_copies INTEGER NOT NULL DEFAULT 1,
            available_copies INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL REFERENCES students(id),
            book_id TEXT NOT NULL REFERENCES books(id),
            issue_date TEXT NOT NULL,
            return_date TEXT
        );
        """)
        if db.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            students = [
                ("S01", "Aarav", ["Fiction", "Mystery", "Science"]),
                ("S02", "Diya", ["Technology", "Science", "Self-help"]),
                ("S03", "Kabir", ["Fiction", "Technology", "Biography"]),
                ("S04", "Meera", ["Mystery", "Self-help", "Biography"]),
            ]
            db.executemany("INSERT INTO students VALUES (?, ?, ?)",
                           [(sid, name, json.dumps(genres)) for sid, name, genres in students])
        if db.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            books = [
                ("B101", "The Alchemist", "Paulo Coelho", "Fiction", 3, 3),
                ("B102", "Wings of Fire", "A. P. J. Abdul Kalam", "Biography", 2, 2),
                ("B103", "Python Basics", "John Smith", "Technology", 3, 3),
                ("B104", "The Silent Patient", "Alex Michaelides", "Mystery", 2, 2),
                ("B105", "A Brief History of Time", "Stephen Hawking", "Science", 2, 2),
                ("B106", "Atomic Habits", "James Clear", "Self-help", 2, 2),
                ("B107", "Clean Code", "Robert C. Martin", "Technology", 2, 2),
                ("B108", "Ikigai", "Héctor García & Francesc Miralles", "Self-help", 2, 2),
            ]
            db.executemany("INSERT INTO books VALUES (?, ?, ?, ?, ?, ?)", books)
        if db.execute("SELECT COUNT(*) FROM issues").fetchone()[0] == 0:
            sample = [
                ("S01", "B101", "2026-10-01", "2026-10-20"),
                ("S01", "B105", "2026-11-12", None),
                ("S02", "B103", "2026-11-01", None),
                ("S03", "B102", "2026-11-05", None),
                ("S04", "B104", "2026-11-10", None),
            ]
            # One student has two active books in this sample to demonstrate
            # that the all-student -> one-current-book mapping is NOT a function.
            db.executemany(
                "INSERT INTO issues (student_id, book_id, issue_date, return_date) VALUES (?, ?, ?, ?)",
                sample
            )
            db.execute("UPDATE books SET available_copies = available_copies - 1 WHERE id IN ('B105','B103','B102','B104')")

def dashboard_data():
    with get_db() as db:
        total_books = db.execute("SELECT COALESCE(SUM(total_copies),0) FROM books").fetchone()[0]
        available = db.execute("SELECT COALESCE(SUM(available_copies),0) FROM books").fetchone()[0]
        students = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        active = db.execute("SELECT COUNT(*) FROM issues WHERE return_date IS NULL").fetchone()[0]
        rows = db.execute("""
            SELECT i.*, s.name AS student_name, b.title AS book_title
            FROM issues i JOIN students s ON s.id=i.student_id
            JOIN books b ON b.id=i.book_id
            ORDER BY i.id DESC
        """).fetchall()
        overdue_total = 0
        today = date.today()
        for row in rows:
            end = parse_day(row["return_date"]) if row["return_date"] else today
            _, _, fine = fine_details(row["issue_date"], end)
            overdue_total += fine
        return {
            "total_books": total_books, "available": available, "students": students,
            "active": active, "overdue_total": overdue_total, "recent": rows[:6]
        }

@app.route("/")
def dashboard():
    return render_template("dashboard.html", stats=dashboard_data(), today=date.today().isoformat())

@app.route("/books", methods=["GET", "POST"])
def books():
    with get_db() as db:
        if request.method == "POST":
            book_id = request.form.get("book_id", "").strip().upper()
            title = request.form.get("title", "").strip()
            author = request.form.get("author", "").strip()
            genre = request.form.get("genre", "").strip()
            try:
                copies = int(request.form.get("copies", "1"))
                if not book_id or not title or not author or not genre or copies < 1:
                    raise ValueError()
                db.execute("INSERT INTO books VALUES (?, ?, ?, ?, ?, ?)",
                           (book_id, title, author, genre, copies, copies))
                flash("Book added successfully.", "success")
            except sqlite3.IntegrityError:
                flash("That book ID already exists.", "error")
            except ValueError:
                flash("Enter valid book details and at least one copy.", "error")
            return redirect(url_for("books"))
        rows = db.execute("SELECT * FROM books ORDER BY title").fetchall()
        studs = db.execute("SELECT id, name FROM students ORDER BY id").fetchall()
        return render_template("books.html", books=rows, students=studs, today=date.today().isoformat())

@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        sid = request.form.get("student_id", "").strip().upper()
        name = request.form.get("name", "").strip()
        genres = sorted({g.strip().title() for g in request.form.get("genres", "").split(",") if g.strip()})
        if not sid or not name or not genres:
            flash("Enter a student ID, a name and at least one genre.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO students VALUES (?, ?, ?)", (sid, name, json.dumps(genres)))
                flash(f"Student {name} ({sid}) added.", "success")
            except sqlite3.IntegrityError:
                flash("That student ID already exists.", "error")
        return redirect(url_for("students"))
    with get_db() as db:
        rows = db.execute("SELECT * FROM students ORDER BY id").fetchall()
        student_data = [{"id": r["id"], "name": r["name"], "genres": json.loads(r["genres"])} for r in rows]
        return render_template("students.html", students=student_data)

@app.route("/issue", methods=["POST"])
def issue_book():
    sid = request.form.get("student_id", "").strip().upper()
    bid = request.form.get("book_id", "").strip().upper()
    issue_date = request.form.get("issue_date", date.today().isoformat())
    try:
        parse_day(issue_date)
        with get_db() as db:
            student = db.execute("SELECT id FROM students WHERE id=?", (sid,)).fetchone()
            book = db.execute("SELECT * FROM books WHERE id=?", (bid,)).fetchone()
            if not student or not book:
                flash("Select a valid student and book.", "error")
            elif book["available_copies"] < 1:
                flash("No available copies of this book.", "error")
            else:
                db.execute("INSERT INTO issues (student_id, book_id, issue_date) VALUES (?, ?, ?)", (sid, bid, issue_date))
                db.execute("UPDATE books SET available_copies=available_copies-1 WHERE id=?", (bid,))
                flash("Book issued successfully.", "success")
    except ValueError:
        flash("Issue date must use YYYY-MM-DD.", "error")
    return redirect(url_for("books"))

@app.route("/return/<int:issue_id>", methods=["POST"])
def return_book(issue_id):
    return_date = request.form.get("return_date", date.today().isoformat())
    try:
        parse_day(return_date)
        with get_db() as db:
            row = db.execute("SELECT * FROM issues WHERE id=? AND return_date IS NULL", (issue_id,)).fetchone()
            if not row:
                flash("This issue record is not currently active.", "error")
            elif parse_day(return_date) < parse_day(row["issue_date"]):
                flash("Return date cannot be earlier than issue date.", "error")
            else:
                _, overdue, fine = fine_details(row["issue_date"], return_date)
                db.execute("UPDATE issues SET return_date=? WHERE id=?", (return_date, issue_id))
                db.execute("UPDATE books SET available_copies=available_copies+1 WHERE id=?", (row["book_id"],))
                flash(f"Book returned. Overdue days: {overdue}; fine: ₹{fine}.", "success")
    except ValueError:
        flash("Return date must use YYYY-MM-DD.", "error")
    return redirect(url_for("fines"))

@app.route("/fines", methods=["GET", "POST"])
def fines():
    result = None
    if request.method == "POST":
        issue = request.form.get("issue_date", "")
        returned = request.form.get("return_date", "")
        try:
            if parse_day(returned) < parse_day(issue):
                raise ValueError()
            borrowed, overdue, amount = fine_details(issue, returned)
            result = {"borrowed": borrowed, "overdue": overdue, "amount": amount}
        except ValueError:
            flash("Enter valid dates. Return date must not be before issue date.", "error")
    with get_db() as db:
        active = db.execute("""
            SELECT i.*, s.name AS student_name, b.title AS book_title
            FROM issues i JOIN students s ON s.id=i.student_id
            JOIN books b ON b.id=i.book_id
            WHERE i.return_date IS NULL ORDER BY i.issue_date
        """).fetchall()
    return render_template("fines.html", result=result, active=active, today=date.today().isoformat())

@app.route("/recommendations", methods=["GET", "POST"])
def recommendations():
    result = None
    with get_db() as db:
        students_rows = db.execute("SELECT * FROM students ORDER BY id").fetchall()
        students_data = [{"id": r["id"], "name": r["name"], "genres": json.loads(r["genres"])} for r in students_rows]
        if request.method == "POST":
            first = request.form.get("student1")
            second = request.form.get("student2")
            a = next((s for s in students_data if s["id"] == first), None)
            b = next((s for s in students_data if s["id"] == second), None)
            if a and b:
                common = set(a["genres"]) & set(b["genres"])
                union = set(a["genres"]) | set(b["genres"])
                only_a = set(a["genres"]) - set(b["genres"])
                only_b = set(b["genres"]) - set(a["genres"])
                recs = db.execute("SELECT * FROM books ORDER BY title").fetchall()
                matched = [dict(book) for book in recs if book["genre"] in common]
                result = {
                    "a": a, "b": b, "common": sorted(common), "union": sorted(union),
                    "only_a": sorted(only_a), "only_b": sorted(only_b), "books": matched
                }
        all_books = db.execute("SELECT * FROM books ORDER BY title").fetchall()
    return render_template("recommendations.html", students=students_data, result=result, books=all_books)

@app.route("/math-lab")
def math_lab():
    with get_db() as db:
        students_rows = db.execute("SELECT * FROM students ORDER BY id").fetchall()
        current = db.execute("""
            SELECT i.student_id, i.book_id, i.issue_date, s.name AS student_name, b.title AS book_title
            FROM issues i JOIN students s ON s.id=i.student_id
            JOIN books b ON b.id=i.book_id
            WHERE i.return_date IS NULL ORDER BY s.id
        """).fetchall()
        counts = {r["id"]: 0 for r in students_rows}
        for row in current:
            counts[row["student_id"]] = counts.get(row["student_id"], 0) + 1
        valid = all(counts[sid] == 1 for sid in counts)
        return render_template("math_lab.html", students=students_rows, current=current, counts=counts, valid=valid)

@app.route("/records")
def records():
    with get_db() as db:
        rows = db.execute("""
            SELECT i.*, s.name AS student_name, b.title AS book_title, b.genre
            FROM issues i JOIN students s ON s.id=i.student_id
            JOIN books b ON b.id=i.book_id ORDER BY i.id DESC
        """).fetchall()
    return render_template("records.html", records=rows)

@app.route("/reset-demo", methods=["POST"])
def reset_demo():
    with get_db() as db:
        db.execute("DELETE FROM issues")
        db.execute("UPDATE books SET available_copies=total_copies")
        sample = [
            ("S01", "B101", "2026-10-01", "2026-10-20"),
            ("S01", "B105", "2026-11-12", None),
            ("S02", "B103", "2026-11-01", None),
            ("S03", "B102", "2026-11-05", None),
            ("S04", "B104", "2026-11-10", None),
        ]
        db.executemany("INSERT INTO issues (student_id, book_id, issue_date, return_date) VALUES (?, ?, ?, ?)", sample)
        db.execute("UPDATE books SET available_copies=available_copies-1 WHERE id IN ('B105','B103','B102','B104')")
    flash("Demo records restored.", "success")
    return redirect(url_for("dashboard"))


# ---------------- Extra discrete-mathematics modules ----------------
def load_students():
    with get_db() as db:
        return [{"id": r["id"], "name": r["name"], "genres": json.loads(r["genres"])}
                for r in db.execute("SELECT * FROM students ORDER BY id")]

def active_pairs():
    with get_db() as db:
        return db.execute("""SELECT i.student_id, i.book_id, b.title, b.genre FROM issues i
            JOIN books b ON b.id=i.book_id WHERE i.return_date IS NULL ORDER BY i.student_id""").fetchall()

@app.route("/logic-lab", methods=["GET", "POST"])
def logic_lab():
    f1 = request.form.get("f1", "p -> q")
    f2 = request.form.get("f2", "~p | q")
    custom = None
    try:
        names, rows = dm.truth_table([f1, f2])
        custom = {"names": names, "rows": rows, "equiv": dm.equivalent(rows),
                  "k1": dm.classify(rows, 0), "k2": dm.classify(rows, 1)}
    except ValueError as e:
        flash(str(e), "error")
    # Fine rule: p = O(r) overdue, q = R(r) still unreturned
    names, rows = dm.truth_table(["p", "q", "p & q", "p -> q", "~p | q"])
    today = date.today()
    with get_db() as db:
        recs = db.execute("SELECT * FROM issues").fetchall()
        n_students = db.execute("SELECT id FROM students").fetchall()
    facts = []
    for r in recs:
        end = parse_day(r["return_date"]) if r["return_date"] else today
        b, o, fine = fine_details(r["issue_date"], end)
        facts.append({"id": r["id"], "student": r["student_id"], "O": o > 0, "R": r["return_date"] is None, "fine": fine, "days": o})
    active_count = {}
    for r in facts:
        if r["R"]: active_count[r["student"]] = active_count.get(r["student"], 0) + 1
    quant = [
        ("∀r ¬O(r)", "Every record is on time", all(not r["O"] for r in facts)),
        ("∃r O(r)", "At least one record is overdue", any(r["O"] for r in facts)),
        ("¬∃r O(r) ≡ ∀r ¬O(r)", "Negation rule: no overdue record exists", not any(r["O"] for r in facts)),
        ("∀r [O(r) → Fine(r) > 0]", "Every overdue record carries a fine", all((not r["O"]) or r["fine"] > 0 for r in facts)),
        ("∀s ∃r R(r)", "Every student holds some book", all(active_count.get(s["id"], 0) >= 1 for s in n_students)),
        ("∃!r R(r) for each s", "Every student holds exactly one book", all(active_count.get(s["id"], 0) == 1 for s in n_students)),
    ]
    return render_template("logic_lab.html", f1=f1, f2=f2, custom=custom, names=names, rows=rows,
                           facts=facts, quant=quant, induction=dm.induction_table(10, FINE_PER_DAY),
                           rate=FINE_PER_DAY)

@app.route("/sets-lab")
def sets_lab():
    studs = load_students()
    a = next((s for s in studs if s["id"] == request.args.get("a")), studs[0] if studs else None)
    b = next((s for s in studs if s["id"] == request.args.get("b")), studs[1] if len(studs) > 1 else a)
    with get_db() as db:
        universe = {r["genre"] for r in db.execute("SELECT genre FROM books")} | {g for s in studs for g in s["genres"]}
    rep = dm.set_report(a["genres"], b["genres"], universe) if a else None
    return render_template("sets_lab.html", students=studs, a=a, b=b, rep=rep)

@app.route("/relations-lab")
def relations_lab():
    studs = load_students()
    ids = [s["id"] for s in studs]
    gen = {s["id"]: set(s["genres"]) for s in studs}
    shares = [(x, y) for x in ids for y in ids if gen[x] & gen[y]]
    rel = dm.relation_properties(ids, shares)
    act = active_pairs()
    per = {}
    for r in act: per.setdefault(r["student_id"], []).append(r)
    f = {sid: rs[0]["book_id"] for sid, rs in per.items() if len(rs) == 1}
    with get_db() as db:
        books = db.execute("SELECT id, genre FROM books ORDER BY id").fetchall()
    g = {b["id"]: b["genre"] for b in books}
    fp = dm.function_properties(f, [b["id"] for b in books]) if f else None
    comp = [(sid, bid, g[bid]) for sid, bid in f.items()]
    gp = dm.function_properties({b["id"]: b["genre"] for b in books}, sorted(set(g.values())))
    return render_template("relations_lab.html", ids=ids, rel=rel, shares=len(shares), act=act,
                           f=f, fp=fp, comp=comp, gp=gp, studs=studs,
                           inverse=[(r["book_id"], r["student_id"]) for r in act])

@app.route("/graph-lab")
def graph_lab():
    studs = load_students()
    act = active_pairs()
    with get_db() as db:
        books = [r["id"] for r in db.execute("SELECT id FROM books ORDER BY id")]
        genres = {r["genre"] for r in db.execute("SELECT genre FROM books")}
    sid = [s["id"] for s in studs]
    edges = [(r["student_id"], r["book_id"]) for r in act]
    deg = {v: 0 for v in sid + books}
    for s_, b_ in edges: deg[s_] += 1; deg[b_] += 1
    # connected components via union-find
    parent = {v: v for v in deg}
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for s_, b_ in edges: parent[find(s_)] = find(b_)
    comps = len({find(v) for v in deg})
    try: k = int(request.args.get("k", 2))
    except ValueError: k = 2
    cnt = dm.counting(len(books), k, len(studs), len(edges), len(genres))
    return render_template("graph_lab.html", sid=sid, books=books, edges=edges, deg=deg,
                           comps=comps, cnt=cnt, degsum=sum(deg.values()),
                           matrix=[[1 if (s_, b_) in set(edges) else 0 for b_ in books] for s_ in sid])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
