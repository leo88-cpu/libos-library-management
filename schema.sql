CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

DROP TABLE IF EXISTS issued_books;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;

-- 1. Books Table
CREATE TABLE books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    total_copies INT NOT NULL CHECK (total_copies >= 0),
    available_copies INT NOT NULL CHECK (available_copies >= 0)
);

-- 2. Members Table
CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    join_date DATE DEFAULT (CURRENT_DATE)
);

-- 3. Issue & Return Records Table
CREATE TABLE issued_books (
    issue_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    issue_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE NULL,
    fine DECIMAL(6, 2) DEFAULT 0.00,
    FOREIGN KEY (book_id) REFERENCES books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);

-- Sample Seed Data
INSERT INTO books (title, author, total_copies, available_copies) VALUES
('Clean Code', 'Robert C. Martin', 5, 4),
('Database System Concepts', 'Abraham Silberschatz', 4, 3),
('Python Crash Course', 'Eric Matthes', 6, 6),
('Designing Data-Intensive Applications', 'Martin Kleppmann', 3, 2);

INSERT INTO members (name, email, join_date) VALUES
('Aarav Sharma', 'aarav@example.com', '2026-11-10'),
('Priya Kulkarni', 'priya@example.com', '2026-11-15'),
('Rohan Deshmukh', 'rohan@example.com', '2026-11-20');

INSERT INTO issued_books (book_id, member_id, issue_date, due_date, return_date, fine) VALUES
(1, 1, '2026-12-01', '2026-12-15', NULL, 0.00),
(2, 2, '2026-11-10', '2026-11-24', '2026-11-27', 30.00),
(4, 3, '2026-11-20', '2026-12-04', NULL, 0.00);
