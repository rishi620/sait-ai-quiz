# quiz.py
import customtkinter as ctk
from tkinter import messagebox
from config import TIME_PER_QUESTION
import database

class QuizWindow:
    def __init__(self, user_id, username, topic, questions, master=None, on_close=None):
        self.user_id = user_id
        self.username = username
        self.topic = topic
        self.questions = questions
        self.master = master
        self.on_close = on_close
        self.current_question = 0
        self.score = 0
        self.correct_count = 0
        self.answers = []           # Store user answers
        self.start_time = None

        if master is None:
            self.root = ctk.CTk()
        else:
            self.root = ctk.CTkToplevel(master)
            self.root.transient(master)
            self.root.grab_set()
        self.root.title(f"AI QuizGen - {topic}")
        self.root.geometry("1100x700")
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self._handle_close)

        self.timer_label = None
        self.time_left = TIME_PER_QUESTION
        self.timer_running = True
        self.timer_job = None

        self.create_quiz_ui()
        self.load_question()

    def _handle_close(self):
        if messagebox.askyesno("Quit", "Do you want to close the quiz?"):
            self.timer_running = False
            if self.timer_job is not None:
                self.root.after_cancel(self.timer_job)
                self.timer_job = None
            self.root.destroy()
            if self.master is not None:
                self.master.deiconify()
            if callable(self.on_close):
                self.on_close()

    def create_quiz_ui(self):
        # Header
        header = ctk.CTkFrame(self.root, height=80)
        header.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(header, text=self.topic, font=ctk.CTkFont(size=20, weight="bold")).pack(side="left", padx=20)
        
        self.timer_label = ctk.CTkLabel(header, text="Time: 02:00", 
                                       font=ctk.CTkFont(size=18, weight="bold"), text_color="orange")
        self.timer_label.pack(side="right", padx=30)

        # Progress
        self.progress_label = ctk.CTkLabel(self.root, 
            text=f"Question {self.current_question + 1} of {len(self.questions)}",
            font=ctk.CTkFont(size=16))
        self.progress_label.pack(pady=5)

        # Question Frame
        self.question_frame = ctk.CTkFrame(self.root, corner_radius=10)
        self.question_frame.pack(pady=10, padx=40, fill="both", expand=True)

        self.question_label = ctk.CTkLabel(self.question_frame, text="", 
                                          font=ctk.CTkFont(size=18), wraplength=900, justify="left")
        self.question_label.pack(pady=30, padx=20)

        # Options
        self.var = ctk.StringVar()
        self.option_buttons = []
        
        for i in range(4):
            btn = ctk.CTkRadioButton(self.question_frame, text="", variable=self.var, 
                                    value=chr(65+i), font=ctk.CTkFont(size=15))
            btn.pack(pady=12, padx=40, anchor="w")
            self.option_buttons.append(btn)

        # Navigation Buttons
        btn_frame = ctk.CTkFrame(self.root)
        btn_frame.pack(pady=20)

        self.next_btn = ctk.CTkButton(btn_frame, text="Next Question →", width=200, height=45,
                                     font=ctk.CTkFont(size=16, weight="bold"), 
                                     command=self.next_question)
        self.next_btn.pack()

        # Start Timer
        self.start_timer()

    def start_timer(self):
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None

        self.time_left = TIME_PER_QUESTION
        self.timer_label.configure(text_color="orange")
        self.update_timer()

    def update_timer(self):
        if self.time_left > 0 and self.timer_running:
            mins, secs = divmod(self.time_left, 60)
            self.timer_label.configure(text=f"Time: {mins:02d}:{secs:02d}")
            
            if self.time_left <= 30:
                self.timer_label.configure(text_color="red")
            
            self.time_left -= 1
            self.timer_job = self.root.after(1000, self.update_timer)
        else:
            self.timer_job = None
            if self.timer_running:
                self.auto_next()

    def load_question(self):
        if self.current_question >= len(self.questions):
            self.finish_quiz()
            return

        q = self.questions[self.current_question]
        options = q.get("options", [])

        if "question" not in q or len(options) != 4 or "answer" not in q:
            messagebox.showerror("Quiz Error", "Invalid question data mila hai. Quiz band kiya ja raha hai.")
            self.finish_quiz()
            return
        
        self.question_label.configure(text=f"Q{self.current_question + 1}. {q['question']}")
        self.var.set("")   # Clear previous selection

        for i, option in enumerate(options):
            self.option_buttons[i].configure(text=option)

        self.progress_label.configure(
            text=f"Question {self.current_question + 1} of {len(self.questions)}"
        )

        self.start_timer()

    def next_question(self):
        selected = self.var.get()
        
        if selected:
            correct_ans = self.questions[self.current_question]['answer']
            self.answers.append(selected)
            
            if selected == correct_ans:
                self.score += 1
                self.correct_count += 1
        else:
            self.answers.append(None)   # Unattempted

        self.current_question += 1
        self.load_question()

    def auto_next(self):
        """Jab timer khatam ho jaye"""
        if self.current_question < len(self.questions):
            self.answers.append(None)   # Unattempted
            self.current_question += 1
            self.load_question()

    def finish_quiz(self):
        self.timer_running = False
        if self.timer_job is not None:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        percentage = (self.correct_count / len(self.questions)) * 100

        # Save result in database
        database.save_quiz_result(
            user_id=self.user_id,
            topic=self.topic,
            total_q=len(self.questions),
            correct=self.correct_count,
            score=round(percentage, 2)
        )

        messagebox.showinfo("Quiz Completed", 
            f"Quiz Finished!\n\n"
            f"Correct Answers: {self.correct_count}/{len(self.questions)}\n"
            f"Score: {percentage:.1f}%\n\n"
            f"Thank you, {self.username}!")

        self.root.destroy()
        if self.master is not None:
            self.master.deiconify()
        if callable(self.on_close):
            self.on_close()

    def run(self):
        self.root.mainloop()