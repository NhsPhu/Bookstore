import customtkinter as ctk
from tkinter import messagebox

class LoginWindow(ctk.CTkToplevel):
    def __init__(self, parent, db, on_success):
        super().__init__(parent)
        self.db = db
        self.on_success = on_success
        self.title("Login")
        self.geometry("320x240")
        self.resizable(False, False)
        
        # Căn giữa màn hình
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 320) // 2
        y = (self.winfo_screenheight() - 240) // 2
        self.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(self, text="ĐĂNG NHẬP HỆ THỐNG", font=("Arial", 16, "bold")).pack(pady=20)
        self.eu = ctk.CTkEntry(self, placeholder_text="Username", width=220)
        self.eu.pack(pady=5)
        self.ep = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=220)
        self.ep.pack(pady=5)
        self.ep.bind("<Return>", self.login)
        ctk.CTkButton(self, text="Đăng nhập", command=self.login, width=220).pack(pady=20)
        self.protocol("WM_DELETE_WINDOW", parent.destroy)
        
    def login(self, e=None):
        u = self.db.login(self.eu.get(), self.ep.get())
        if u: 
            self.on_success(u)
            self.destroy()
        else: 
            messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu")
