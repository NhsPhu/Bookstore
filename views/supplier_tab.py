import customtkinter as ctk
from tkinter import ttk, messagebox

class SupplierTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.setup_ui()
        self.load_data()
        
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        left = ctk.CTkFrame(self)
        left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(left, text="DANH SÁCH NCC", font=("Arial", 14, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(left, columns=("id","n","p"), show="headings")
        self.tree.heading("n", text="Tên NCC"); self.tree.column("n", width=150)
        self.tree.heading("p", text="SĐT"); self.tree.column("p", width=100)
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        
        right = ctk.CTkFrame(self)
        right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        ctk.CTkLabel(right, text="THÔNG TIN CHI TIẾT", font=("Arial", 14, "bold")).pack(pady=5)
        
        frm = ctk.CTkFrame(right)
        frm.pack(fill="x", padx=10)
        ctk.CTkLabel(frm, text="Tên NCC:").grid(row=0, column=0, sticky="w")
        self.en = ctk.CTkEntry(frm, width=200); self.en.grid(row=0, column=1, pady=5)
        ctk.CTkLabel(frm, text="SĐT:").grid(row=1, column=0, sticky="w")
        self.ep = ctk.CTkEntry(frm, width=200); self.ep.grid(row=1, column=1, pady=5)
        ctk.CTkLabel(frm, text="Địa chỉ:").grid(row=2, column=0, sticky="w")
        self.ea = ctk.CTkEntry(frm, width=200); self.ea.grid(row=2, column=1, pady=5)
        
        btn = ctk.CTkFrame(right)
        btn.pack(pady=10)
        ctk.CTkButton(btn, text="Thêm", command=self.add, width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Sửa", command=self.upd, width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Xóa", command=self.dele, fg_color="red", width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Clear", command=self.clear, fg_color="gray", width=60).pack(side="left", padx=2)
        
        self.htree = ttk.Treeview(right, columns=("c","d","t"), show="headings", height=8)
        self.htree.heading("c", text="Mã phiếu"); self.htree.heading("t", text="Tổng tiền")
        self.htree.pack(fill="both", expand=True, padx=5, pady=5)

    def load_data(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.db.get_suppliers_full(): 
            self.tree.insert("", "end", values=(r[0], r[1], r[2]))

    def on_select(self, e):
        try:
            sid = self.tree.item(self.tree.selection()[0], "values")[0]
            r = next(x for x in self.db.get_suppliers_full() if str(x[0])==str(sid))
            self.sid = r[0]
            self.en.delete(0,"end"); self.en.insert(0, r[1])
            self.ep.delete(0,"end"); self.ep.insert(0, r[2])
            self.ea.delete(0,"end"); self.ea.insert(0, r[3])
            
            for i in self.htree.get_children(): self.htree.delete(i)
            for h in self.db.get_supplier_history(self.sid): 
                self.htree.insert("", "end", values=(h[0], h[1], "{:,.0f}".format(h[2])))
        except: 
            pass

    def add(self): 
        self.db.add_supplier(self.en.get(), self.ep.get(), self.ea.get())
        self.load_data()
        self.clear()

    def upd(self): 
        if hasattr(self,'sid'): 
            self.db.update_supplier(self.sid, self.en.get(), self.ep.get(), self.ea.get())
            self.load_data()

    def dele(self): 
        if hasattr(self,'sid') and self.db.delete_supplier(self.sid)[0]: 
            self.load_data()
            self.clear()

    def clear(self):
        self.en.delete(0,"end"); self.ep.delete(0,"end"); self.ea.delete(0,"end")
        if hasattr(self,'sid'): del self.sid
