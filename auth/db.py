import sqlite3
import bcrypt
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "learnix.db")

def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            vector_path TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

def signup_user(name, email, password):
    try:
        conn = get_connection()
        c = conn.cursor()
        password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        c.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                  (name, email, password_hash))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        return True, user_id
    except sqlite3.IntegrityError:
        return False, "Email already registered."
    except Exception as e:
        return False, str(e)

def login_user(email, password):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()
    if user and bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        return True, dict(user)
    return False, "Invalid email or password."

def add_book(user_id, book_name, file_path, vector_path):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO books (user_id, book_name, file_path, vector_path) VALUES (?, ?, ?, ?)",
              (user_id, book_name, file_path, vector_path))
    conn.commit()
    book_id = c.lastrowid
    conn.close()
    return book_id

def get_user_books(user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE user_id = ? ORDER BY uploaded_at DESC", (user_id,))
    books = [dict(row) for row in c.fetchall()]
    conn.close()
    return books

def delete_book(book_id, user_id):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM books WHERE id = ? AND user_id = ?", (book_id, user_id))
    book = c.fetchone()
    if book:
        c.execute("DELETE FROM books WHERE id = ?", (book_id,))
        conn.commit()
        conn.close()
        return dict(book)
    conn.close()
    return None
