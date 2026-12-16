import os, sqlite3, csv, io, logging
from pathlib import Path
from datetime import date, datetime
from flask import Flask, render_template, request, redirect, url_for, flash, make_response

BASE = Path(__file__).resolve().parent
DB = Path(os.environ.get("DATABASE_PATH", BASE/"instance"/"expenses.db"))
DB.parent.mkdir(parents=True, exist_ok=True)
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-before-deploying")
logging.basicConfig(filename=BASE/"app.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS expenses(
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL,
          amount REAL NOT NULL CHECK(amount>0), category TEXT NOT NULL,
          expense_date TEXT NOT NULL, note TEXT DEFAULT '')""")

def validated(form):
    title, category = form.get("title","").strip(), form.get("category","").strip()
    try: amount = round(float(form.get("amount","")), 2)
    except (ValueError, TypeError): raise ValueError("Enter a valid amount.")
    try: date.fromisoformat(form.get("expense_date",""))
    except ValueError: raise ValueError("Enter a valid date.")
    if not title or not category: raise ValueError("Title and category are required.")
    if amount <= 0: raise ValueError("Amount must be greater than zero.")
    return title, amount, category, form["expense_date"], form.get("note","").strip()

@app.route("/")
def home():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    try: datetime.strptime(month, "%Y-%m")
    except ValueError: month = datetime.today().strftime("%Y-%m")
    with connect() as c:
        expenses = c.execute("SELECT * FROM expenses WHERE substr(expense_date,1,7)=? ORDER BY expense_date DESC,id DESC",(month,)).fetchall()
        total = c.execute("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE substr(expense_date,1,7)=?",(month,)).fetchone()[0]
        count = len(expenses)
        categories = c.execute("SELECT category,SUM(amount) total FROM expenses WHERE substr(expense_date,1,7)=? GROUP BY category ORDER BY total DESC",(month,)).fetchall()
    return render_template("home.html", expenses=expenses,total=total,count=count,categories=categories,month=month)

@app.post("/add")
def add():
    try:
        values = validated(request.form)
        with connect() as c: c.execute("INSERT INTO expenses(title,amount,category,expense_date,note) VALUES(?,?,?,?,?)", values)
        log.info("Expense added")
        flash("Expense added successfully.", "success")
    except ValueError as e: flash(str(e), "error")
    except sqlite3.Error:
        log.exception("Database error adding expense")
        flash("Database error. Please try again.", "error")
    return redirect(url_for("home"))

@app.route("/edit/<int:item_id>", methods=["GET","POST"])
def edit(item_id):
    with connect() as c:
        item = c.execute("SELECT * FROM expenses WHERE id=?",(item_id,)).fetchone()
        if item is None:
            flash("Expense not found.", "error")
            return redirect(url_for("home"))
        if request.method == "POST":
            try:
                values = validated(request.form)
                c.execute("UPDATE expenses SET title=?,amount=?,category=?,expense_date=?,note=? WHERE id=?", values+(item_id,))
                log.info("Expense updated id=%s", item_id)
                flash("Expense updated.", "success")
                return redirect(url_for("home"))
            except ValueError as e: flash(str(e), "error")
    return render_template("edit.html", item=item)

@app.post("/delete/<int:item_id>")
def delete(item_id):
    try:
        with connect() as c: cur = c.execute("DELETE FROM expenses WHERE id=?", (item_id,))
        flash("Expense deleted." if cur.rowcount else "Expense not found.", "success")
        log.info("Delete request id=%s", item_id)
    except sqlite3.Error:
        log.exception("Database error deleting expense")
        flash("Could not delete expense.", "error")
    return redirect(url_for("home"))

@app.get("/export")
def export():
    month = request.args.get("month", datetime.today().strftime("%Y-%m"))
    with connect() as c:
        rows = c.execute("SELECT id,title,amount,category,expense_date,note FROM expenses WHERE substr(expense_date,1,7)=?",(month,)).fetchall()
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(["ID","Title","Amount","Category","Date","Note"])
    writer.writerows([tuple(r) for r in rows])
    response = make_response(stream.getvalue())
    response.headers["Content-Disposition"] = f"attachment; filename=expenses-{month}.csv"
    response.headers["Content-Type"] = "text/csv"
    return response

@app.errorhandler(404)
def missing(_): return "Page not found", 404

init_db()
if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
