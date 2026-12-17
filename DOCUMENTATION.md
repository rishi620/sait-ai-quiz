# AI QuizGen - Project Documentation

AI QuizGen ek Python desktop quiz application hai jo `CustomTkinter` GUI ke saath kaam karta hai.  
Application user login/register, AI-based quiz generation, timed quiz flow, result saving, aur admin dashboard provide karta hai.

## Table of Contents

- Overview
- Features
- Tech Stack
- Project Structure
- How It Works (Flow)
- Setup and Installation
- Running the Project
- Module-wise Documentation
- Database Schema
- Configuration
- Error Handling and Fallbacks
- Known Limitations
- Suggested Improvements
- Troubleshooting
- Quick Start for Developers

## Overview

Is project ka primary goal hai dynamic quizzes generate karna aur user ke performance data ko local SQLite database mein store karna.

Do roles supported hain:

- `admin`: dashboard access, users aur quiz history dekh sakta hai.
- `user`: topic select karke quiz attempt kar sakta hai.

## Features

- Login + new account registration
- Secure password hashing (`SHA-256`)
- Role-based navigation (Admin/User)
- Topic-based AI quiz generation (Gemini API)
- Automatic fallback questions agar AI response fail ho
- Timer-based each question attempt
- Quiz score calculation aur database save
- Admin dashboard:
  - total users
  - total quiz attempts
  - users list
  - quiz history table

## Tech Stack

- **Language:** Python 3
- **GUI:** `customtkinter` + `tkinter.ttk`
- **Database:** SQLite (`users.db`)
- **AI Integration:** Google Generative AI (`google-generativeai`)
- **Data Handling:** JSON parsing + normalization

## Project Structure

```text
AI gui quiz/
├── main.py              # Entry point
├── auth.py              # Login, registration, role routing
├── quiz_selection.py    # Topic, question count, difficulty selection
├── ai_generator.py      # AI question generation + fallback logic
├── quiz.py              # Timed quiz engine and scoring
├── admin.py             # Admin dashboard and analytics view
├── database.py          # DB init, auth queries, result persistence
├── config.py            # App settings, constants, API key
└── users.db             # Auto-created SQLite database file
```

## How It Works (Flow)

1. App `main.py` se start hoti hai.
2. `LoginWindow` open hota hai (`auth.py`).
3. Login success par role check hota hai:
   - Admin -> `AdminPanel`
   - User -> `QuizSelectionWindow`
4. User topic/difficulty/questions select karta hai.
5. `ai_generator.generate_questions()` AI se MCQ set generate karta hai.
6. `QuizWindow` question-by-question timed quiz chalata hai.
7. Final score calculate hota hai aur `quiz_history` table mein save hota hai.
8. Admin dashboard se complete data monitor hota hai.

## Setup and Installation

### 1) Requirements

- Python 3.9+ recommended
- Internet connection (AI question generation ke liye)

### 2) Create virtual environment (recommended)

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install customtkinter google-generativeai
```

> Note: `tkinter` usually Python ke saath bundled hota hai.

## Running the Project

```bash
python main.py
```

On first run:

- `users.db` file auto-create hogi.
- Default admin account auto-create hoga:
  - Username: `admin`
  - Password: `admin123`

## Module-wise Documentation

### `main.py`

- App entry point.
- `LoginWindow` initialize karke main loop start karta hai.

### `auth.py`

- Login screen + register popup render karta hai.
- `database.init_database()` call karke DB ensure karta hai.
- `verify_login()` se credentials validate karta hai.
- Role ke basis par next window open karta hai.

### `quiz_selection.py`

- User se input leta hai:
  - topic
  - number of questions (`5/10/15/20`)
  - difficulty (`Easy/Medium/Hard`)
- AI generation progress ke liye loading popup dikhata hai.
- Questions milne par `QuizWindow` launch karta hai.

### `ai_generator.py`

- Gemini model (`gemini-flash-latest`) se quiz generate karta hai.
- Strict JSON format prompt use karta hai.
- Response sanitize/normalize karta hai:
  - non-list / invalid structure reject
  - exactly 4 options required
  - answer A/B/C/D validation
- AI fail hone par fallback questions return karta hai.

### `quiz.py`

- Quiz runtime engine:
  - current question state
  - selected answers tracking
  - per-question timer
- Timer finish hone par auto-next behavior.
- Quiz complete hone par:
  - percentage calculate
  - DB save (`save_quiz_result`)
  - result popup show

### `admin.py`

- Admin dashboard with two tabs:
  - `All Users`
  - `Quiz History`
- SQLite se live stats fetch karta hai:
  - total users
  - total quiz attempts
- Logout flow handle karta hai aur login window restore karta hai.

### `database.py`

- SQLite DB initialization aur table creation.
- Password hashing helper (`hash_password`).
- APIs:
  - `register_user`
  - `verify_login`
  - `save_quiz_result`
- Default admin insertion with hashed password.

### `config.py`

- UI size/theme/colors constants.
- Quiz timing settings.
- API key and admin credentials constants.

## Database Schema

### `users`

- `id` (INTEGER, PK, AUTOINCREMENT)
- `username` (TEXT, UNIQUE, NOT NULL)
- `password` (TEXT, NOT NULL) -> hashed value
- `role` (TEXT, default `user`)
- `created_at` (TEXT datetime)

### `quiz_history`

- `id` (INTEGER, PK, AUTOINCREMENT)
- `user_id` (INTEGER, FK -> users.id)
- `topic` (TEXT, NOT NULL)
- `total_questions` (INTEGER)
- `correct_answers` (INTEGER)
- `score` (REAL)
- `date` (TEXT datetime)

## Configuration

Main configurable values `config.py` mein hain:

- `WINDOW_WIDTH`, `WINDOW_HEIGHT`
- `TIME_PER_QUESTION`
- `DEFAULT_NUM_QUESTIONS`
- `GEMINI_API_KEY`
- `ADMIN_USERNAME`, `ADMIN_PASSWORD`

## Error Handling and Fallbacks

- Invalid login -> error popup
- Registration validation:
  - empty fields
  - username length
  - password length
  - password mismatch
  - duplicate username
- AI package/API key missing -> fallback questions
- AI invalid response -> normalization + fallback
- Invalid question payload in runtime -> safe quiz termination

## Known Limitations

- API key currently `config.py` mein hardcoded hai (recommended: environment variable).
- Password hashing mein salt use nahi ho raha.
- Quiz history filtering/search/export features nahi hain.
- AI generated options format kabhi kabhi noisy ho sakta hai (`A.` prefixes mixed formatting).
- Automated tests (unit/integration) currently nahi hain.

## Suggested Improvements

- `.env` support add karo (`python-dotenv`) and API key externalize karo.
- Password hashing upgrade to `bcrypt`/`argon2`.
- Admin dashboard mein filters + CSV export add karo.
- Quiz review screen add karo (correct vs wrong answers breakdown).
- Retry strategy for AI API and better JSON repair logic.
- Logging framework add karo (`logging` module based file logs).
- Test suite create karo (`pytest`).

## Troubleshooting

- **`ModuleNotFoundError: customtkinter`**  
  `pip install customtkinter`

- **`ModuleNotFoundError: google.generativeai`**  
  `pip install google-generativeai`

- **AI questions generate nahi ho rahe**  
  API key check karo. Fallback questions automatically use honge.

- **Blank / old DB data reset karna ho**  
  App close karke `users.db` delete karo, phir app dobara run karo.

## Quick Start for Developers

1. Install dependencies
2. Run `python main.py`
3. Login with:
   - Admin: `admin / admin123`
   - Ya naya user register karo
4. User flow test:
   - topic select
   - quiz attempt
   - score save verify
5. Admin flow test:
   - users tab
   - quiz history tab
