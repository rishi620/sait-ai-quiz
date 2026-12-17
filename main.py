# main.py
import customtkinter as ctk
from auth import LoginWindow

if __name__ == "__main__":
    print("Starting AI QuizGen...")
    app = LoginWindow()
    app.run()