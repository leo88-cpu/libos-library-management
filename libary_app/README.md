# 📚 LibOS — Library Management System

A full-stack **Library Management System** built with **Python (Flask)**, **MySQL**, and a dark-mode **HTML/CSS** admin dashboard. Designed to manage book inventory, member registrations, book circulation, and automated overdue fine calculations using relational database design and SQL `JOIN` operations.

---

## ✨ Key Features

- **Normalized MySQL Database Schema:** Structured relational tables (`books`, `members`, `issued_books`) with Primary Keys, Foreign Keys (`ON DELETE CASCADE`), and `CHECK` constraints.
- **Real-Time Inventory Tracking:** Automatically decrements `available_copies` when a book is issued and increments stock upon return, preventing out-of-stock checkouts.
- **Automated Fine Calculation:** Computes overdue fines dynamically (`₹10/day`) based on the difference between `due_date` and `return_date`.
- **SQL JOIN Circulation Logs:** Combines data across `issued_books`, `books`, and `members` using multi-table `INNER JOIN` queries for a unified audit view.
- **Dark-Mode Admin Dashboard:** Responsive black/slate UI featuring live KPI stat cards, quick-action forms, and flash notifications.

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask, `mysql-connector-python`
- **Database:** MySQL 8.0
- **Frontend:** HTML5, CSS3 (Jinja2 Templates)

---

## 🗄️ Database Schema

```text
books (book_id [PK], title, author, total_copies, available_copies)
members (member_id [PK], name, email [UNIQUE], join_date)
issued_books (issue_id [PK], book_id [FK], member_id [FK], issue_date, due_date, return_date, fine)
```

---

## 📁 Project Structure

```text
libary_app/
├── app.py              # Flask routes, MySQL connection, and business logic
├── schema.sql          # Database creation script, constraints, and sample data
├── templates/
│   └── index.html      # Dark-mode dashboard UI template
├── static/
│   └── style.css       # Custom dark theme styling
└── README.md           # Project documentation
```

---

## 🚀 Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com
cd library-management-system
```

### 2. Install Dependencies
```bash
pip install flask mysql-connector-python
```

### 3. Set Up the MySQL Database
Import `schema.sql` using MySQL Workbench or the MySQL CLI:
```bash
mysql -u root -p < schema.sql
```

### 4. Run the Application
```bash
python app.py
```
Enter your MySQL `root` password when prompted in the terminal, then open **`http://127.0.0.1:5000`** in your browser.

---

## 👨‍💻 Author

**Ritesh Gandhi**  
- GitHub: [@leo88-cpu](https://github.com)  
- Location: Pune, Maharashtra
