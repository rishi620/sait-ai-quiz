# auth.py
import customtkinter as ctk
from tkinter import messagebox
import database
import config

class LoginWindow:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title(config.TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.resizable(False, False)

        # Center Window
        self.center_window()

        self.create_login_ui()
        database.init_database()   # Database initialize

    def center_window(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - config.WINDOW_WIDTH) // 2
        y = (screen_height - config.WINDOW_HEIGHT) // 2
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}+{x}+{y}")

    def create_login_ui(self):
        # Title
        title = ctk.CTkLabel(self.root, text="AI QuizGen", 
                            font=ctk.CTkFont(size=42, weight="bold"))
        title.pack(pady=40)

        subtitle = ctk.CTkLabel(self.root, text="Intelligent Quiz with AI", 
                               font=ctk.CTkFont(size=18))
        subtitle.pack(pady=5)

        # Login Frame
        login_frame = ctk.CTkFrame(self.root, corner_radius=15)
        login_frame.pack(pady=30, padx=100, fill="both", expand=True)

        ctk.CTkLabel(login_frame, text="Login", font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)

        # Username
        self.username_entry = ctk.CTkEntry(login_frame, placeholder_text="Username", 
                                          width=300, height=40, font=ctk.CTkFont(size=14))
        self.username_entry.pack(pady=12)

        # Password
        self.password_entry = ctk.CTkEntry(login_frame, placeholder_text="Password", 
                                          width=300, height=40, font=ctk.CTkFont(size=14), show="*")
        self.password_entry.pack(pady=12)

        # Login Button
        login_btn = ctk.CTkButton(login_frame, text="Login", width=300, height=45, 
                                 font=ctk.CTkFont(size=16, weight="bold"),
                                 command=self.login)
        login_btn.pack(pady=20)

        # Register Button (Optional)
        register_btn = ctk.CTkButton(login_frame, text="Create New Account", width=300, height=35,
                                    fg_color="transparent", border_width=2,
                                    command=self.show_register)
        register_btn.pack(pady=5)

        # Admin Note
        note = ctk.CTkLabel(login_frame, text="Admin Login: admin / admin123", 
                           text_color="gray", font=ctk.CTkFont(size=12))
        note.pack(pady=20)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Username aur Password dono daaliye!")
            return

        result = database.verify_login(username, password)

        if result:
            messagebox.showinfo("Success", f"Welcome {username}!")

            if result["role"] == "admin":
                self.open_admin_panel()
            else:
                self.open_quiz_selection(result["user_id"], username)
        else:
            messagebox.showerror("Failed", "Galat Username ya Password!")

    def show_register(self):
        register_window = ctk.CTkToplevel(self.root)
        register_window.title("Create New Account")
        register_window.geometry("420x360")
        register_window.resizable(False, False)
        register_window.grab_set()

        ctk.CTkLabel(
            register_window,
            text="Create Account",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).pack(pady=(25, 10))

        username_entry = ctk.CTkEntry(
            register_window,
            placeholder_text="Choose username",
            width=280,
            height=40,
        )
        username_entry.pack(pady=10)

        password_entry = ctk.CTkEntry(
            register_window,
            placeholder_text="Choose password",
            width=280,
            height=40,
            show="*",
        )
        password_entry.pack(pady=10)

        confirm_entry = ctk.CTkEntry(
            register_window,
            placeholder_text="Confirm password",
            width=280,
            height=40,
            show="*",
        )
        confirm_entry.pack(pady=10)

        def submit_registration():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            confirm_password = confirm_entry.get().strip()

            if not username or not password or not confirm_password:
                messagebox.showerror("Error", "Saare fields bharna zaroori hai.")
                return

            if len(username) < 3:
                messagebox.showerror("Error", "Username kam se kam 3 characters ka hona chahiye.")
                return

            if len(password) < 4:
                messagebox.showerror("Error", "Password kam se kam 4 characters ka hona chahiye.")
                return

            if password != confirm_password:
                messagebox.showerror("Error", "Password match nahi kar rahe.")
                return

            if database.register_user(username, password):
                messagebox.showinfo("Success", "Account create ho gaya. Ab login karo.")
                register_window.destroy()
                self.username_entry.delete(0, "end")
                self.username_entry.insert(0, username)
                self.password_entry.delete(0, "end")
                self.password_entry.focus()
            else:
                messagebox.showerror("Error", "Yeh username already exist karta hai.")

        ctk.CTkButton(
            register_window,
            text="Create Account",
            width=280,
            height=42,
            command=submit_registration,
        ).pack(pady=(20, 10))

    def open_admin_panel(self):
        from admin import AdminPanel
        self.root.withdraw()
        admin_panel = AdminPanel(username="Admin", master=self.root)
        admin_panel.run()

    def open_quiz_selection(self, user_id, username):
        from quiz_selection import QuizSelectionWindow
        self.root.withdraw()
        quiz_selection = QuizSelectionWindow(user_id=user_id, username=username, master=self.root)
        quiz_selection.run()

    def run(self):
        self.root.mainloop()


# Agar directly is file ko run karoge toh yeh chalega
if __name__ == "__main__":
    app = LoginWindow()
    app.run()