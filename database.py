# database.py
import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path

DB_NAME = Path(__file__).with_name("users.db")

def init_database():
    """Database initialize aur tables create karega"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TEXT NOT NULL
        )
    ''')

    # Quiz History Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            topic TEXT NOT NULL,
            total_questions INTEGER,
            correct_answers INTEGER,
            score REAL,
            date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    # Default Admin Account
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        hashed_pass = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password, role, created_at)
            VALUES (?, ?, ?, ?)
        ''', ("admin", hashed_pass, "admin", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(username, password, role="user"):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        hashed_pass = hash_password(password)
        cursor.execute('''
            INSERT INTO users (username, password, role, created_at)
            VALUES (?, ?, ?, ?)
        ''', (username, hashed_pass, role, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Username already exists
    finally:
        conn.close()

def verify_login(username, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    hashed_pass = hash_password(password)
    
    cursor.execute("SELECT id, role FROM users WHERE username=? AND password=?", 
                   (username, hashed_pass))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {"user_id": result[0], "role": result[1]}
    return None

def save_quiz_result(user_id, topic, total_q, correct, score):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute('''
        INSERT INTO quiz_history (user_id, topic, total_questions, correct_answers, score, date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, topic, total_q, correct, score, date))
    conn.commit()
    conn.close()