import os
import getpass
from typing import Any, cast
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from datetime import date, timedelta

app = Flask(__name__)
app.secret_key = "library_secret_key"

# Prompt for MySQL root password once in terminal (works across Flask auto-reloads)
DB_PASSWORD = os.environ.get("MYSQL_PWD") or getpass.getpass("Enter your MySQL root password: ")
os.environ["MYSQL_PWD"] = DB_PASSWORD

last_db_error = ""

def get_connection():
    global last_db_error
    try:
        return mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password=DB_PASSWORD,
            database="library_db"
        )
    except Error as e:
        last_db_error = str(e)
        print(f"Database error: {e}")
        return None

@app.route("/")
def dashboard():
    conn = get_connection()
    if not conn:
        return f"<h3>Connection Failed:</h3><p>{last_db_error}</p>"

    cursor = conn.cursor(dictionary=True)

    # Fetch KPI Stats
    cursor.execute("SELECT COALESCE(SUM(total_copies), 0) AS total, COALESCE(SUM(available_copies), 0) AS available FROM books")
    book_stats = cast(dict[str, Any], cursor.fetchone() or {"total": 0, "available": 0})

    cursor.execute("SELECT COUNT(*) AS count FROM members")
    member_row = cast(dict[str, Any], cursor.fetchone() or {"count": 0})
    member_count = member_row["count"]

    cursor.execute("SELECT COUNT(*) AS active_loans FROM issued_books WHERE return_date IS NULL")
    loan_row = cast(dict[str, Any], cursor.fetchone() or {"active_loans": 0})
    active_loans = loan_row["active_loans"]

    cursor.execute("SELECT COALESCE(SUM(fine), 0) AS collected_fines FROM issued_books")
    fine_row = cast(dict[str, Any], cursor.fetchone() or {"collected_fines": 0})
    total_fines = fine_row["collected_fines"]

    # Fetch Books & Members
    cursor.execute("SELECT * FROM books ORDER BY book_id DESC")
    books = cast(list[dict[str, Any]], cursor.fetchall())

    cursor.execute("SELECT * FROM members ORDER BY member_id DESC")
    members = cast(list[dict[str, Any]], cursor.fetchall())

    # Fetch Circulation Records using SQL JOINs
    cursor.execute("""
        SELECT i.issue_id, b.title, m.name, i.issue_date, i.due_date, i.return_date, i.fine
        FROM issued_books i
        JOIN books b ON i.book_id = b.book_id
        JOIN members m ON i.member_id = m.member_id
        ORDER BY i.issue_id DESC
    """)
    records = cast(list[dict[str, Any]], cursor.fetchall())

    cursor.close()
    conn.close()

    return render_template(
        "index.html",
        book_stats=book_stats,
        member_count=member_count,
        active_loans=active_loans,
        total_fines=total_fines,
        books=books,
        members=members,
        records=records
    )

@app.route("/add_book", methods=["POST"])
def add_book():
    title = request.form["title"]
    author = request.form["author"]
    copies = int(request.form["copies"])

    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO books (title, author, total_copies, available_copies) VALUES (%s, %s, %s, %s)",
            (title, author, copies, copies)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash(f"Added '{title}' to catalog.", "success")
    return redirect(url_for("dashboard"))

@app.route("/add_member", methods=["POST"])
def add_member():
    name = request.form["name"]
    email = request.form["email"]

    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO members (name, email) VALUES (%s, %s)", (name, email))
            conn.commit()
            flash(f"Registered member '{name}'.", "success")
        except Error as e:
            flash(f"Error registering member: {e}", "error")
        finally:
            cursor.close()
            conn.close()
    return redirect(url_for("dashboard"))

@app.route("/issue_book", methods=["POST"])
def issue_book():
    book_id = int(request.form["book_id"])
    member_id = int(request.form["member_id"])

    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT available_copies FROM books WHERE book_id = %s", (book_id,))
        res = cast(dict[str, Any] | None, cursor.fetchone())

        if res and int(res["available_copies"]) > 0:
            issue_date = date.today()
            due_date = issue_date + timedelta(days=14)
            cursor.execute(
                "INSERT INTO issued_books (book_id, member_id, issue_date, due_date) VALUES (%s, %s, %s, %s)",
                (book_id, member_id, issue_date, due_date)
            )
            cursor.execute("UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s", (book_id,))
            conn.commit()
            flash(f"Book issued! Due on {due_date}.", "success")
        else:
            flash("Book is out of stock.", "error")

        cursor.close()
        conn.close()
    return redirect(url_for("dashboard"))

@app.route("/return_book/<int:issue_id>", methods=["POST"])
def return_book(issue_id):
    fine_per_day = 10.00
    conn = get_connection()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT book_id, due_date, return_date FROM issued_books WHERE issue_id = %s", (issue_id,))
        record = cast(dict[str, Any] | None, cursor.fetchone())

        if record and record["return_date"] is None:
            book_id = record["book_id"]
            due_date = cast(date, record["due_date"])
            return_date = date.today()
            overdue_days = (return_date - due_date).days
            fine = max(0.0, overdue_days * fine_per_day)

            cursor.execute(
                "UPDATE issued_books SET return_date = %s, fine = %s WHERE issue_id = %s",
                (return_date, fine, issue_id)
            )
            cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s", (book_id,))
            conn.commit()
            flash(f"Book returned! Fine calculated: ₹{fine:.2f}", "success")

        cursor.close()
        conn.close()
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=True)
