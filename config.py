# config.py
import os
import customtkinter as ctk

# ================== GUI Theme Settings ==================
ctk.set_appearance_mode("dark")           # "dark" ya "light"
ctk.set_default_color_theme("blue")

# ================== Window Settings ==================
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700
TITLE = "AI QuizGen - Intelligent Quiz App"

# ================== Colors ==================
PRIMARY_COLOR = "#1f6aa5"
SUCCESS_COLOR = "#4CAF50"
WARNING_COLOR = "#ff9800"
DANGER_COLOR = "#f44336"
BG_COLOR = "#212121"

# ================== Quiz Settings ==================
TIME_PER_QUESTION = 120          # 2 minutes in seconds
DEFAULT_NUM_QUESTIONS = 10

# ================== AI Settings ==================
# Gemini API key ko env var se load karo taaki key code mein hardcode na ho
GEMINI_API_KEY = "AIzaSyDYkEUFBwTQL-x4jrRj0oDkOZUEe5vsjX8"

# ================== Admin Credentials ==================
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"        # Project ke liye simple rakh rahe hain (baad mein change kar sakte ho)