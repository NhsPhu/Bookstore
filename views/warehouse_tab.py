import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import csv

class WarehouseTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.cart = []
        self.setup_ui()
        
    def setup_ui(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabview.add("Nhập Hàng")
        self.tabview.add("Lịch Sử Kho")
        
        # --- TAB NHẬP HÀNG ---
        fr_imp = self.tabview.tab("Nhập Hàng")
        fr_imp.grid_columnconfigure(0, weight=1)
        fr_imp.grid_columnconfigure(1, weight=2)
        fr_imp.grid_rowconfigure(0, weight=1)

        # Left Control
        ctrl_panel = ctk.CTkFrame(fr_imp)
        ctrl_panel.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        
        ctk.CTkLabel(ctrl_panel, text="TẠO PHIẾU NHẬP", font=("Arial", 14, "bold")).pack(pady=10)
        
        ctk.CTkLabel(ctrl_panel, text="Nhà cung cấp:").pack(anchor="w", padx=10)
        self.cb_sup = ctk.CTkComboBox(ctrl_panel, width=280)
        self.cb_sup.pack(padx=10, pady=5)
        
        ctk.CTkLabel(ctrl_panel, text="Chọn Sách:").pack(anchor="w", padx=10)
        self.cb_book = ctk.CTkComboBox(ctrl_panel, width=280)
        self.cb_book.pack(padx=10, pady=5)
        self.cb_book.bind("<<ComboboxSelected>>", self.on_book_select)
        
        grid_inp = ctk.CTkFrame(ctrl_panel, fg_color="transparent")
        grid_inp.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(grid_inp, text="Số lượng:").grid(row=0, column=0, padx=5)
        self.ent_qty = ctk.CTkEntry(grid_inp, width=80)
        self.ent_qty.grid(row=0, column=1, padx=5)
        ctk.CTkLabel(grid_inp, text="Giá nhập:").grid(row=0, column=2, padx=5)
        self.ent_price = ctk.CTkEntry(grid_inp, width=100)
        self.ent_price.grid(row=0, column=3, padx=5)
        
        ctk.CTkButton(ctrl_panel, text="⬇ Thêm vào phiếu", command=self.add_cart).pack(fill="x", padx=10, pady=15)
        ctk.CTkLabel(ctrl_panel, text="Ghi chú phiếu:").pack(anchor="w", padx=10)
        self.ent_note = ctk.CTkEntry(ctrl_panel)
        self.ent_note.pack(fill="x", padx=10, pady=5)

        # Right Cart
        cart_panel = ctk.CTkFrame(fr_imp)
        cart_panel.grid(row=0, column=1, sticky="nsew")
        
        cols = ("sku", "title", "qty", "price", "total")
        self.tr_cart = ttk.Treeview(cart_panel, columns=cols, show="headings")
        self.tr_cart.heading("sku", text="SKU"); self.tr_cart.column("sku", width=60)
        self.tr_cart.heading("title", text="Tên Sách"); self.tr_cart.column("title", width=200)
        self.tr_cart.heading("qty", text="SL"); self.tr_cart.column("qty", width=50)
        self.tr_cart.heading("price", text="Giá nhập"); self.tr_cart.column("price", width=100)
        self.tr_cart.heading("total", text="Thành tiền"); self.tr_cart.column("total", width=120)
        self.tr_cart.pack(fill="both", expand=True, padx=5, pady=5)
        
        bot_pnl = ctk.CTkFrame(cart_panel)
        bot_pnl.pack(fill="x", padx=5, pady=5)
        self.lbl_tot = ctk.CTkLabel(bot_pnl, text="Tổng tiền: 0 VND", font=("Arial", 14, "bold"), text_color="#4ade80")
        self.lbl_tot.pack(side="left", padx=10)
        ctk.CTkButton(bot_pnl, text="💾 LƯU PHIẾU NHẬP", command=self.save_ticket, fg_color="green").pack(side="right", padx=5)
        ctk.CTkButton(bot_pnl, text="❌ Xóa dòng", command=self.del_row, fg_color="red", width=80).pack(side="right", padx=5)

        # --- TAB LỊCH SỬ ---
        fr_hist = self.tabview.tab("Lịch Sử Kho")
        ctl = ctk.CTkFrame(fr_hist)
        ctl.pack(fill="x", pady=5)
        ctk.CTkButton(ctl, text="🔄 Làm mới", command=self.load_hist, width=100).pack(side="left")
        ctk.CTkButton(ctl, text="📤 Xuất Excel/CSV", command=self.export_history, width=120).pack(side="right")
        
        self.tr_log = ttk.Treeview(fr_hist, columns=("d", "c", "t", "a", "v", "s"), show="headings")
        self.tr_log.heading("d", text="Ngày"); self.tr_log.column("d", width=120)
        self.tr_log.heading("c", text="Mã Ref"); self.tr_log.column("c", width=80)
        self.tr_log.heading("t", text="Sách"); self.tr_log.column("t", width=200)
        self.tr_log.heading("a", text="Hành động"); self.tr_log.column("a", width=100)
        self.tr_log.heading("v", text="+/-"); self.tr_log.column("v", width=60)
        self.tr_log.heading("s", text="Tồn cuối"); self.tr_log.column("s", width=60)
        self.tr_log.pack(fill="both", expand=True, pady=5)

    def refresh_data(self):
        self.cb_sup.configure(values = [f"{s[0]} - {s[1]}" for s in self.db.get_suppliers()])
        books = self.db.get_books_simple()
        self.map_book = {f"{b[1]} - {b[2]}": b for b in books}
        self.cb_book.configure(values = list(self.map_book.keys()))
        self.load_hist()

    def on_book_select(self, e):
        v = self.cb_book.get()
        if v in self.map_book:
            cost = self.map_book[v][3]
            self.ent_price.delete(0, "end"); self.ent_price.insert(0, int(cost) if cost else 0)
            self.ent_qty.focus()

    def add_cart(self):
        v = self.cb_book.get()
        if v not in self.map_book: return
        try:
            q = int(self.ent_qty.get()); p = float(self.ent_price.get())
            if q<=0 or p<0: raise ValueError
        except: 
            messagebox.showwarning("Lỗi", "Số liệu sai")
            return
            
        b = self.map_book[v]; tot = q*p
        self.cart.append((b[0], b[1], b[2], q, p, tot))
        self.tr_cart.insert("", "end", values=(b[1], b[2], q, "{:,.0f}".format(p), "{:,.0f}".format(tot)))
        self.lbl_tot.configure(text=f"Tổng tiền: {sum(x[5] for x in self.cart):,.0f} VND")
        self.ent_qty.delete(0, "end")
        self.cb_book.set("")

    def del_row(self):
        s = self.tr_cart.selection()
        if s:
            idx = self.tr_cart.index(s[0])
            self.tr_cart.delete(s[0])
            self.cart.pop(idx)
            self.lbl_tot.configure(text=f"Tổng tiền: {sum(x[5] for x in self.cart):,.0f} VND")

    def save_ticket(self):
        s_val = self.cb_sup.get()
        if not s_val or not self.cart: 
            messagebox.showwarning("Lỗi", "Thiếu dữ liệu")
            return
            
        sup_id = int(s_val.split(" - ")[0])
        items = [(x[0], x[3], x[4]) for x in self.cart]
        ok, msg = self.db.create_import_ticket(sup_id, items, self.ent_note.get())
        if ok:
            messagebox.showinfo("OK", msg)
            self.cart = []
            self.ent_note.delete(0, "end")
            for i in self.tr_cart.get_children(): self.tr_cart.delete(i)
            self.lbl_tot.configure(text="Tổng: 0 VND")
            self.load_hist()
        else: 
            messagebox.showerror("Lỗi", msg)

    def load_hist(self):
        for i in self.tr_log.get_children(): self.tr_log.delete(i)
        for r in self.db.get_inventory_logs(): self.tr_log.insert("", "end", values=r)

    def export_history(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")])
        if path:
            try:
                with open(path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Ngày", "Mã", "Tên sách", "Hành động", "Số lượng", "Tồn kho"])
                    for item in self.tr_log.get_children(): 
                        writer.writerow(self.tr_log.item(item)["values"])
                messagebox.showinfo("OK", "Xuất file thành công")
            except Exception as e: 
                messagebox.showerror("Lỗi", str(e))
