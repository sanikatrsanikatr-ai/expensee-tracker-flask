from flask import Flask , request , jsonify
import sqlite3
from datetime import datetime
app = Flask(__name__)
def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT CHECK(type IN ('Income','Expense')) NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()

def get_db():
    conn=sqlite3.connect('expense.db')
    conn.row_factory=sqlite3.Row
    return conn
@app.route("/transaction", methods=["POST"])
def add_transaction():
    data = request.get_json()
    date = datetime.strptime(data['date'],'%Y-%m-%d')
    conn=get_db()
    conn.execute("""
            INSERT INTO transactions (date, type, category, amount, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
        date,
        data["type"],
        data["category"],
        data["amount"],
        data.get("description", "")
    ))
    conn.commit()
    conn.close()
    return jsonify({"message": "Transaction added"}),201


@app.route("/transactions", methods=["GET"])
def get_transactions():
    conn=get_db()
    rows=conn.execute(""" select * from transactions""").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/summary/monthly", methods=["GET"])
def monthly_summary():
    month=request.args.get("month")
    year=request.args.get("year")
    conn=get_db()
    rows = conn.execute("""
           SELECT type, SUM(amount) as total
           FROM transactions
           WHERE strftime('%m', date) = ? AND strftime('%Y', date) = ?
           GROUP BY type
       """, (month, year)).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@app.route("/summary/category", methods=["GET"])
def category_summary():
    conn=get_db()
    rows = conn.execute("""
           SELECT type, SUM(amount) as total,date
           FROM transactions
           WHERE type = 'Expense'
           GROUP BY category """).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)



#C:\Users\trsha\PycharmProjects
