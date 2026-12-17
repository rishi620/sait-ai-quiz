# admin.py
import customtkinter as ctk
from tkinter import messagebox, ttk
import database
from datetime import datetime


class AdminPanel:
    def __init__(self, username="Admin", master=None):
        self.username = username
        self.master = master
        if master is None:
            self.root = ctk.CTk()
        else:
            self.root = ctk.CTkToplevel(master)
            self.root.transient(master)
            self.root.grab_set()
        self.root.title("AI QuizGen - Admin Dashboard")
        self.root.geometry("1200x750")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.logout)

        self.create_admin_ui()

    def create_admin_ui(self):
        # Header Frame
        header = ctk.CTkFrame(self.root, height=80, fg_color="#1f6aa5")
        header.pack(fill="x", padx=0, pady=0)

        title = ctk.CTkLabel(header, text="Admin Dashboard", 
                            font=ctk.CTkFont(size=28, weight="bold"), text_color="white")
        title.pack(side="left", padx=30, pady=20)

        welcome = ctk.CTkLabel(header, text=f"Welcome, {self.username}", 
                              font=ctk.CTkFont(size=16), text_color="white")
        welcome.pack(side="right", padx=30, pady=20)

        logout_btn = ctk.CTkButton(header, text="Logout", width=100, height=35,
                                  fg_color="red", hover_color="#c62828",
                                  command=self.logout)
        logout_btn.pack(side="right", padx=20)

        # Main Content Frame
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Statistics Section (Left Side)
        stats_frame = ctk.CTkFrame(main_frame, width=300)
        stats_frame.pack(side="left", fill="y", padx=(0, 15), pady=10)

        ctk.CTkLabel(stats_frame, text="📊 Statistics", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)

        self.total_users_label = ctk.CTkLabel(stats_frame, text="Total Users: Loading...", 
                                             font=ctk.CTkFont(size=16))
        self.total_users_label.pack(pady=12, padx=20, anchor="w")

        self.total_quizzes_label = ctk.CTkLabel(stats_frame, text="Total Quiz Attempts: Loading...", 
                                               font=ctk.CTkFont(size=16))
        self.total_quizzes_label.pack(pady=12, padx=20, anchor="w")

        refresh_btn = ctk.CTkButton(stats_frame, text="Refresh Data", 
                                   command=self.load_statistics)
        refresh_btn.pack(pady=30, padx=20)

        # Right Side - Tabs
        tabview = ctk.CTkTabview(main_frame)
        tabview.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Tab 1: All Users
        tab_users = tabview.add("All Users")
        self.create_users_tab(tab_users)

        # Tab 2: Quiz History
        tab_history = tabview.add("Quiz History")
        self.create_history_tab(tab_history)

        # Load initial data
        self.load_statistics()
        self.load_users()
        self.load_quiz_history()

    def create_users_tab(self, parent):
        # Treeview for Users
        columns = ("ID", "Username", "Role", "Created At")
        self.users_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150, anchor="center")

        self.users_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.users_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.users_tree.configure(yscrollcommand=scrollbar.set)

    def create_history_tab(self, parent):
        columns = ("ID", "User ID", "Topic", "Questions", "Correct", "Score (%)", "Date")
        self.history_tree = ttk.Treeview(parent, columns=columns, show="headings", height=15)

        for col in columns:
            self.history_tree.heading(col, text=col)
            width = 120 if col in ["ID", "User ID", "Questions", "Correct"] else 180
            self.history_tree.column(col, width=width, anchor="center")

        self.history_tree.pack(fill="both", expand=True, padx=10, pady=10)

        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.history_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.history_tree.configure(yscrollcommand=scrollbar.set)

    def load_statistics(self):
        conn = database.sqlite3.connect(database.DB_NAME)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM quiz_history")
        total_quizzes = cursor.fetchone()[0]

        conn.close()

        self.total_users_label.configure(text=f"Total Users: {total_users}")
        self.total_quizzes_label.configure(text=f"Total Quiz Attempts: {total_quizzes}")

    def load_users(self):
        # Clear previous data
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)

        conn = database.sqlite3.connect(database.DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, role, created_at FROM users ORDER BY id")
        users = cursor.fetchall()
        conn.close()

        for user in users:
            self.users_tree.insert("", "end", values=user)

    def load_quiz_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        conn = database.sqlite3.connect(database.DB_NAME)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT q.id, q.user_id, q.topic, q.total_questions, 
                   q.correct_answers, q.score, q.date 
            FROM quiz_history q 
            ORDER BY q.date DESC
        ''')
        history = cursor.fetchall()
        conn.close()

        for record in history:
            self.history_tree.insert("", "end", values=record)

    def logout(self):
        if messagebox.askyesno("Logout", "Do you want to logout?"):
            self.root.destroy()
            if self.master is not None:
                self.master.deiconify()
                self.master.focus_force()
            else:
                from auth import LoginWindow
                app = LoginWindow()
                app.run()

    def run(self):
        self.root.mainloop()