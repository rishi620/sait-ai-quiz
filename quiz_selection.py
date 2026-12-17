# quiz_selection.py
import customtkinter as ctk
from tkinter import messagebox
import ai_generator
from quiz import QuizWindow


class QuizSelectionWindow:
    def __init__(self, user_id, username, master=None):
        self.user_id = user_id
        self.username = username
        self.master = master

        if master is None:
            self.root = ctk.CTk()
        else:
            self.root = ctk.CTkToplevel(master)
            self.root.transient(master)
            self.root.grab_set()

        self.root.title("AI QuizGen - Create New Test")
        self.root.geometry("900x650")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.go_back)

        self.create_ui()

    def create_ui(self):
        header = ctk.CTkLabel(
            self.root,
            text="Create New AI Quiz",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        header.pack(pady=30)

        welcome = ctk.CTkLabel(
            self.root,
            text=f"Welcome, {self.username}!",
            font=ctk.CTkFont(size=16),
        )
        welcome.pack(pady=5)

        main_frame = ctk.CTkFrame(self.root, corner_radius=15)
        main_frame.pack(pady=20, padx=80, fill="both", expand=True)

        ctk.CTkLabel(
            main_frame,
            text="Enter Topic / Subject",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=40, pady=(30, 5))

        self.topic_entry = ctk.CTkEntry(
            main_frame,
            placeholder_text="e.g. Photosynthesis, Python OOP, Indian History 1857",
            width=700,
            height=45,
            font=ctk.CTkFont(size=14),
        )
        self.topic_entry.pack(pady=8, padx=40)

        ctk.CTkLabel(
            main_frame,
            text="Number of Questions",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=40, pady=(25, 5))

        self.num_questions = ctk.CTkComboBox(
            main_frame,
            values=["5", "10", "15", "20"],
            width=700,
            height=40,
            font=ctk.CTkFont(size=14),
        )
        self.num_questions.set("10")
        self.num_questions.pack(pady=8, padx=40)

        ctk.CTkLabel(
            main_frame,
            text="Difficulty Level",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=40, pady=(25, 5))

        self.difficulty = ctk.CTkComboBox(
            main_frame,
            values=["Easy", "Medium", "Hard"],
            width=700,
            height=40,
            font=ctk.CTkFont(size=14),
        )
        self.difficulty.set("Medium")
        self.difficulty.pack(pady=8, padx=40)

        generate_btn = ctk.CTkButton(
            main_frame,
            text="Generate Questions & Start Quiz",
            height=55,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color="#1f6aa5",
            hover_color="#15507d",
            command=self.start_quiz,
        )
        generate_btn.pack(pady=40, padx=40)

        back_btn = ctk.CTkButton(
            self.root,
            text="Back to Login",
            width=200,
            height=35,
            fg_color="transparent",
            command=self.go_back,
        )
        back_btn.pack(pady=10)

    def start_quiz(self):
        topic = self.topic_entry.get().strip()
        if not topic:
            messagebox.showerror("Error", "Please enter a topic!")
            return

        try:
            num_q = int(self.num_questions.get())
        except Exception:
            num_q = 10

        difficulty = self.difficulty.get().lower()

        loading = ctk.CTkToplevel(self.root)
        loading.title("Generating Questions")
        loading.geometry("400x200")
        loading.grab_set()

        label = ctk.CTkLabel(
            loading,
            text="AI is generating questions...\nPlease wait",
            font=ctk.CTkFont(size=16),
        )
        label.pack(pady=50)

        self.root.update()

        questions = None
        try:
            questions = ai_generator.generate_questions(
                topic=topic,
                num_questions=num_q,
                difficulty=difficulty,
            )
        finally:
            loading.destroy()

        if not questions:
            messagebox.showerror("Error", "No questions generated. Try again.")
            return

        messagebox.showinfo("Success", f"{len(questions)} questions generated successfully!")

        self.root.withdraw()
        quiz_app = QuizWindow(
            user_id=self.user_id,
            username=self.username,
            topic=topic,
            questions=questions,
            master=self.root,
            on_close=self.root.deiconify,
        )
        quiz_app.run()

    def go_back(self):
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