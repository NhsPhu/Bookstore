import customtkinter as ctk
from tkinter import ttk, messagebox, simpledialog
import os

class POSTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.cart_items = {}
        self.setup_ui()
        
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=6)
        self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)
        
        # --- LEFT ---
        left = ctk.CTkFrame(self, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew", padx=(0,2))
        
        srch = ctk.CTkFrame(left, fg_color="transparent")
        srch.pack(fill="x", padx=10, pady=10)
        self.ent_search = ctk.CTkEntry(srch, placeholder_text="Nhập tên sách hoặc SKU...", height=40, font=("Arial", 14))
        self.ent_search.pack(side="left", fill="x", expand=True, padx=(0,5))
        self.ent_search.bind("<Return>", self.quick_add_by_search)
        ctk.CTkButton(srch, text="🔎", width=50, height=40, command=self.load_books).pack(side="left")

        cols = ("sku", "title", "price", "stock")
        self.tree_prod = ttk.Treeview(left, columns=cols, show="headings")
        self.tree_prod.heading("sku", text="SKU"); self.tree_prod.column("sku", width=80)
        self.tree_prod.heading("title", text="Tên Sách"); self.tree_prod.column("title", width=250)
        self.tree_prod.heading("price", text="Giá"); self.tree_prod.column("price", width=80)
        self.tree_prod.heading("stock", text="Tồn"); self.tree_prod.column("stock", width=50)
        self.tree_prod.pack(fill="both", expand=True, padx=10, pady=(0,10))
        self.tree_prod.bind("<Double-1>", self.add_to_cart_click)

        # --- RIGHT ---
        right = ctk.CTkFrame(self, corner_radius=0, fg_color="#1e1e1e")
        right.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(right, text="HÓA ĐƠN", font=("Arial", 18, "bold")).pack(pady=15)
        
        c_cols = ("title", "qty", "price", "total")
        self.tree_cart = ttk.Treeview(right, columns=c_cols, show="headings", height=12)
        self.tree_cart.heading("title", text="Mặt hàng"); self.tree_cart.column("title", width=150)
        self.tree_cart.heading("qty", text="SL"); self.tree_cart.column("qty", width=40)
        self.tree_cart.heading("price", text="Đơn giá"); self.tree_cart.column("price", width=80)
        self.tree_cart.heading("total", text="Tiền"); self.tree_cart.column("total", width=90)
        self.tree_cart.pack(fill="both", expand=True, padx=10)

        act = ctk.CTkFrame(right, fg_color="transparent")
        act.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(act, text="➕", width=40, command=lambda: self.adjust_qty(1)).pack(side="left", padx=2)
        ctk.CTkButton(act, text="➖", width=40, command=lambda: self.adjust_qty(-1)).pack(side="left", padx=2)
        ctk.CTkButton(act, text="🗑️ Xóa", width=60, fg_color="red", command=self.remove_item).pack(side="right")

        info = ctk.CTkFrame(right, fg_color="#2b2b2b")
        info.pack(fill="x", padx=10, pady=10)
        
        cust_row = ctk.CTkFrame(info, fg_color="transparent")
        cust_row.pack(fill="x", pady=5)
        self.ent_phone_search = ctk.CTkEntry(cust_row, placeholder_text="SĐT Khách...", width=150)
        self.ent_phone_search.pack(side="left", padx=5)
        ctk.CTkButton(cust_row, text="Tìm KH", width=60, command=self.find_customer).pack(side="left")
        self.lbl_cust_name = ctk.CTkLabel(cust_row, text="Khách vãng lai", font=("Arial", 11, "bold"))
        self.lbl_cust_name.pack(side="right", padx=10)
        self.current_customer_id = None

        disc_row = ctk.CTkFrame(info, fg_color="transparent")
        disc_row.pack(fill="x", pady=5)
        ctk.CTkLabel(disc_row, text="Giảm giá (%/VND):").pack(side="left", padx=5)
        self.ent_discount = ctk.CTkEntry(disc_row, width=100)
        self.ent_discount.insert(0, "0")
        self.ent_discount.pack(side="right", padx=10)
        self.ent_discount.bind("<KeyRelease>", self.update_totals)

        self.lbl_subtotal = ctk.CTkLabel(right, text="Tạm tính: 0", anchor="e")
        self.lbl_subtotal.pack(fill="x", padx=20)
        
        self.lbl_final = ctk.CTkLabel(right, text="0 VND", font=("Arial", 24, "bold"), text_color="#4ade80", anchor="e")
        self.lbl_final.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkButton(right, text="THANH TOÁN (F5)", command=self.checkout, height=50, font=("Arial", 14, "bold"), fg_color="green", hover_color="#22c55e").pack(fill="x", padx=10, pady=(0, 20))

    def load_books(self):
        for i in self.tree_prod.get_children(): self.tree_prod.delete(i)
        for b in self.db.get_book_by_sku_or_name(self.ent_search.get()):
            self.tree_prod.insert("", "end", values=(b[1], b[2], "{:,.0f}".format(b[3]), b[4]), tags=(b[0],))

    def quick_add_by_search(self, event):
        k = self.ent_search.get()
        if not k: return
        books = self.db.get_book_by_sku_or_name(k)
        if len(books)==1: 
            self.add_item_logic(books[0])
            self.ent_search.delete(0, "end")
        else: 
            self.load_books()

    def add_to_cart_click(self, e):
        try:
            item = self.tree_prod.selection()[0]
            sku = self.tree_prod.item(item, "values")[0]
            book = self.db.get_book_by_sku_or_name(sku)[0]
            self.add_item_logic(book)
        except: 
            pass

    def add_item_logic(self, row):
        bid, sku, title, price_decimal, stock = row
        price = float(price_decimal) 

        if stock <= 0: 
            messagebox.showwarning("Hết hàng", f"'{title}' đã hết.")
            return
        
        if bid in self.cart_items:
            if self.cart_items[bid]['qty'] + 1 > stock: 
                messagebox.showwarning("Kho", "Hết tồn kho!")
                return
            self.cart_items[bid]['qty'] += 1
        else: 
            self.cart_items[bid] = {'sku': sku, 'title': title, 'price': price, 'qty': 1, 'stock': stock}
        
        self.render_cart()

    def adjust_qty(self, d):
        try:
            s = self.tree_cart.selection()[0]
            idx = self.tree_cart.index(s)
            bid = list(self.cart_items.keys())[idx]
            nq = self.cart_items[bid]['qty'] + d
            if nq > 0 and nq <= self.cart_items[bid]['stock']: 
                self.cart_items[bid]['qty'] = nq
                self.render_cart()
        except: 
            pass

    def remove_item(self):
        try:
            s = self.tree_cart.selection()[0]
            idx = self.tree_cart.index(s)
            del self.cart_items[list(self.cart_items.keys())[idx]]
            self.render_cart()
        except: 
            pass

    def render_cart(self):
        for i in self.tree_cart.get_children(): self.tree_cart.delete(i)
        sub = 0
        for bid, i in self.cart_items.items():
            tot = i['qty']*i['price']
            sub+=tot
            self.tree_cart.insert("", "end", values=(i['title'], i['qty'], "{:,.0f}".format(i['price']), "{:,.0f}".format(tot)))
        self.lbl_subtotal.configure(text=f"Tạm tính: {sub:,.0f}")
        self.update_totals()

    def get_discount_value(self, sub):
        raw = self.ent_discount.get().strip()
        try:
            if raw.endswith("%"): return sub * (float(raw.replace("%",""))/100)
            return float(raw)
        except: return 0.0

    def update_totals(self, e=None):
        sub_txt = self.lbl_subtotal.cget("text").replace("Tạm tính: ","").replace(",","")
        sub = float(sub_txt) if sub_txt else 0
        disc = self.get_discount_value(sub)
        final = max(0, sub - disc)
        self.lbl_final.configure(text=f"{final:,.0f} VND")

    def find_customer(self):
        p = self.ent_phone_search.get()
        if not p: 
            self.current_customer_id=None
            self.lbl_cust_name.configure(text="Khách vãng lai")
            return
        c = self.db.get_customer_by_phone(p)
        if c: 
            self.current_customer_id = c[0]
            self.lbl_cust_name.configure(text=f"{c[1]} ({c[5]})")
        else:
            if messagebox.askyesno("Tìm", "Chưa có KH này. Tạo mới?"):
                n = simpledialog.askstring("Tên", "Nhập tên KH:")
                if n: 
                    self.db.add_customer(n, p, "")
                    self.find_customer()

    def checkout(self):
        if not self.cart_items: return
        sub = float(self.lbl_subtotal.cget("text").replace("Tạm tính: ","").replace(",",""))
        disc = self.get_discount_value(sub)
        cn = self.lbl_cust_name.cget("text").split(" (")[0]
        if messagebox.askyesno("Thanh toán", f"Tổng: {sub-disc:,.0f} VND?"):
            ok, code = self.db.create_order(self.current_customer_id, cn, [(bid, i['qty'], i['price']) for bid, i in self.cart_items.items()], disc)
            if ok:
                messagebox.showinfo("OK", "Thanh toán thành công!")
                self.print_receipt(code, cn, disc)
                self.cart_items={}
                self.render_cart()
                self.load_books()
            else: 
                messagebox.showerror("Lỗi", code)

    def print_receipt(self, code, cname, disc):
        try:
            with open(f"HD_{code}.txt", "w", encoding="utf-8") as f:
                f.write(f"HOA DON: {code}\nKH: {cname}\n")
                f.write("-" * 30 + "\n")
                tot=0
                for _, i in self.cart_items.items():
                    t = i['qty']*i['price']
                    tot+=t
                    f.write(f"{i['title']} x{i['qty']} : {t:,.0f}\n")
                f.write("-" * 30 + "\n")
                f.write(f"GIAM: {disc:,.0f}\nTONG: {tot-disc:,.0f} VND\n")
            os.startfile(f"HD_{code}.txt")
        except: 
            pass
