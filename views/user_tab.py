import customtkinter as ctk
from tkinter import ttk

class UserTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.setup()
        self.load()
        
    def setup(self):
        l = ctk.CTkFrame(self)
        l.pack(side="left", fill="y", padx=5, pady=5)
        
        ctk.CTkLabel(l, text="QUẢN LÝ NHÂN VIÊN", font=("Arial", 14, "bold")).pack(pady=10)
        ctk.CTkLabel(l, text="User:").pack(anchor="w")
        self.eu = ctk.CTkEntry(l)
        self.eu.pack(pady=5)
        
        ctk.CTkLabel(l, text="Pass:").pack(anchor="w")
        self.ep = ctk.CTkEntry(l, show="*")
        self.ep.pack(pady=5)
        
        ctk.CTkLabel(l, text="Name:").pack(anchor="w")
        self.en = ctk.CTkEntry(l)
        self.en.pack(pady=5)
        
        ctk.CTkLabel(l, text="Role:").pack(anchor="w")
        self.er = ctk.CTkComboBox(l, values=["admin","warehouse","cashier"])
        self.er.pack(pady=5)
        
        ctk.CTkButton(l, text="Tạo mới", command=self.add, fg_color="green").pack(pady=15, fill="x")
        ctk.CTkButton(l, text="Xóa", command=self.dele, fg_color="red").pack(fill="x")
        
        r = ctk.CTkFrame(self)
        r.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        self.tr = ttk.Treeview(r, columns=("id","u","n","r"), show="headings")
        for c, t in zip(["id","u","n","r"], ["ID","User","Tên","Quyền"]): 
            self.tr.heading(c, text=t)
        self.tr.pack(fill="both", expand=True)

    def load(self): 
        self.tr.delete(*self.tr.get_children())
        for x in self.db.get_users():
            self.tr.insert("", "end", values=x)

    def add(self): 
        self.db.add_user(self.eu.get(), self.ep.get(), self.en.get(), self.er.get())
        self.load()

    def dele(self):
        try: 
            self.db.delete_user(self.tr.item(self.tr.selection()[0], "values")[0])
            self.load()
        except: 
            pass
