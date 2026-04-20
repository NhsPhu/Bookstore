import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os

class BookTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.image_path = ""
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)

        left_frame = ctk.CTkFrame(self, width=480, corner_radius=0)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 2))
        left_frame.grid_propagate(False)

        ctk.CTkLabel(left_frame, text="THÔNG TIN SÁCH", font=("Arial", 18, "bold")).pack(pady=(15, 10))

        self.scrollable_form = ctk.CTkScrollableFrame(left_frame, label_text="Nhập liệu")
        self.scrollable_form.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.entries = {}

        def create_group_frame(parent):
            fr = ctk.CTkFrame(parent, fg_color="transparent")
            fr.pack(fill="x", pady=5)
            fr.grid_columnconfigure(1, weight=1)
            fr.grid_columnconfigure(4, weight=1)
            return fr

        def add_field(parent, lbl_text, key, row, col_idx, colspan=1):
            lbl_col = 0 if col_idx == 0 else 3
            ent_col = 1 if col_idx == 0 else 4
            
            ctk.CTkLabel(parent, text=lbl_text, anchor="w").grid(row=row, column=lbl_col, sticky="w", padx=(5, 5), pady=5)
            
            e = ctk.CTkEntry(parent)
            real_colspan = 4 if colspan > 1 else 1
            
            e.grid(row=row, column=ent_col, columnspan=real_colspan, sticky="ew", padx=(0, 5), pady=5)
            self.entries[key] = e
            return e

        # GROUP 1: CƠ BẢN
        grp_basic = create_group_frame(self.scrollable_form)
        add_field(grp_basic, "SKU (*)", "sku", 0, 0)
        add_field(grp_basic, "ISBN", "isbn", 0, 1)

        ctk.CTkLabel(grp_basic, text="Tên Sách (*)", anchor="w").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entries['title'] = ctk.CTkEntry(grp_basic)
        self.entries['title'].grid(row=1, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        add_field(grp_basic, "Tác giả", "author", 2, 0)
        
        ctk.CTkLabel(grp_basic, text="Thể loại").grid(row=2, column=3, sticky="w", padx=5)
        self.combo_cat = ctk.CTkComboBox(grp_basic, state="readonly")
        self.combo_cat.grid(row=2, column=4, sticky="ew", padx=(0, 5), pady=5)

        # GROUP 2: KINH DOANH
        grp_biz = create_group_frame(self.scrollable_form)
        add_field(grp_biz, "Giá Nhập", "cost", 0, 0)
        add_field(grp_biz, "Giá Bán", "sell", 0, 1)
        
        ctk.CTkLabel(grp_biz, text="Nhà CC").grid(row=1, column=0, sticky="w", padx=5)
        self.combo_sup = ctk.CTkComboBox(grp_biz, state="readonly")
        self.combo_sup.grid(row=1, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        ctk.CTkLabel(grp_biz, text="Trạng thái").grid(row=2, column=0, sticky="w", padx=5)
        self.combo_status = ctk.CTkComboBox(grp_biz, values=["Đang kinh doanh", "Ngừng kinh doanh"], state="readonly")
        self.combo_status.set("Đang kinh doanh")
        self.combo_status.grid(row=2, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        # GROUP 3: CHI TIẾT
        grp_det = create_group_frame(self.scrollable_form)
        add_field(grp_det, "Năm XB", "year", 0, 0)
        add_field(grp_det, "Số trang", "pages", 0, 1)
        add_field(grp_det, "Nặng (g)", "weight", 1, 0)
        
        ctk.CTkLabel(grp_det, text="Mô tả").grid(row=2, column=0, sticky="nw", padx=5, pady=5)
        self.txt_desc = ctk.CTkTextbox(grp_det, height=80)
        self.txt_desc.grid(row=2, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)
        
        ctk.CTkButton(grp_det, text="📂 Ảnh Bìa", command=self.choose_image, width=80).grid(row=3, column=0, padx=5, pady=10)
        self.lbl_img = ctk.CTkLabel(grp_det, text="Chưa chọn ảnh", text_color="gray")
        self.lbl_img.grid(row=3, column=1, columnspan=3, sticky="w", padx=5)

        btn_box = ctk.CTkFrame(left_frame, fg_color="transparent")
        btn_box.pack(fill="x", padx=10, pady=10)
        btn_box.grid_columnconfigure((0,1,2,3), weight=1)
        
        ctk.CTkButton(btn_box, text="Lưu Mới", command=self.save_book, fg_color="#10b981").grid(row=0, column=0, padx=2, sticky="ew")
        ctk.CTkButton(btn_box, text="Cập nhật", command=self.update_book, fg_color="#3b82f6").grid(row=0, column=1, padx=2, sticky="ew")
        ctk.CTkButton(btn_box, text="Clear", command=self.clear_form, fg_color="gray").grid(row=0, column=3, padx=2, sticky="ew")

        # RIGHT FRAME
        right_frame = ctk.CTkFrame(self, corner_radius=0)
        right_frame.grid(row=0, column=1, sticky="nsew")
        
        search_fr = ctk.CTkFrame(right_frame)
        search_fr.pack(fill="x", padx=10, pady=10)
        
        self.entry_search = ctk.CTkEntry(search_fr, placeholder_text="Nhập từ khóa tìm kiếm (Tên, SKU)...", height=35)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(0,5))
        self.entry_search.bind("<Return>", lambda e: self.load_data())
        
        ctk.CTkButton(search_fr, text="Tìm kiếm", width=80, height=35, command=self.load_data).pack(side="left")

        cols = ("id", "sku", "title", "cat", "price", "stock", "status")
        self.tree = ttk.Treeview(right_frame, columns=cols, show="headings")
        self.tree.heading("id", text="ID"); self.tree.column("id", width=40, anchor="center")
        self.tree.heading("sku", text="SKU"); self.tree.column("sku", width=80)
        self.tree.heading("title", text="Tên Sách"); self.tree.column("title", width=250)
        self.tree.heading("cat", text="Thể loại"); self.tree.column("cat", width=100)
        self.tree.heading("price", text="Giá Bán"); self.tree.column("price", width=100, anchor="e")
        self.tree.heading("stock", text="Tồn"); self.tree.column("stock", width=50, anchor="center")
        self.tree.heading("status", text="Trạng thái"); self.tree.column("status", width=120)
        
        sb = ttk.Scrollbar(right_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        
        self.tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
        sb.pack(side="right", fill="y", pady=10, padx=(0,10))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def choose_image(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg")])
        if p: 
            self.image_path = p
            self.show_image(p)

    def show_image(self, p):
        try:
            img = Image.open(p).resize((80, 80))
            self.photo = ImageTk.PhotoImage(img)
            self.lbl_img.configure(image=self.photo, text="")
        except: 
            self.lbl_img.configure(image="", text="Lỗi Ảnh")

    def get_form_data(self):
        sku = self.entries['sku'].get(); title = self.entries['title'].get()
        if not sku or not title: return None
        cat_id = next((i for i, n in self.cats if n == self.combo_cat.get()), None)
        sup_id = next((i for i, n in self.sups if n == self.combo_sup.get()), None)
        try:
            cost = float(self.entries['cost'].get() or 0); sell = float(self.entries['sell'].get() or 0)
            w = float(self.entries['weight'].get() or 0); y = int(self.entries['year'].get() or 0)
            pg = int(self.entries['pages'].get() or 0)
        except: 
            messagebox.showwarning("Lỗi", "Số liệu không hợp lệ (Phải là số)")
            return None
        return (sku, self.entries['isbn'].get(), title, self.entries['author'].get(), cat_id, sup_id, cost, sell, y, pg, w, self.txt_desc.get("0.0", "end").strip(), self.image_path, self.combo_status.get())

    def save_book(self):
        d = self.get_form_data()
        if d:
            ok, msg = self.db.add_book(d)
            if ok: 
                messagebox.showinfo("Thành công", msg)
                self.load_data()
                self.clear_form()
            else: 
                messagebox.showerror("Lỗi", msg)

    def update_book(self):
        if hasattr(self, 'selected_id'):
            d = self.get_form_data()
            if d and self.db.update_book(self.selected_id, d): 
                messagebox.showinfo("Thành công", "Đã cập nhật sách")
                self.load_data()

    def load_data(self):
        self.cats = self.db.get_categories()
        self.sups = self.db.get_suppliers()
        self.combo_cat.configure(values = [c[1] for c in self.cats])
        self.combo_sup.configure(values = [s[1] for s in self.sups])
        
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.db.get_books_full_info(self.entry_search.get()):
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[4], "{:,.0f}".format(r[7]), r[8], r[9]))

    def on_select(self, event):
        try:
            item = self.tree.selection()[0]
            bid = self.tree.item(item, "values")[0]
            row = next((r for r in self.db.get_books_full_info() if str(r[0])==str(bid)), None)
            if row:
                self.selected_id = row[0]
                self.entries['sku'].delete(0, "end"); self.entries['sku'].insert(0, row[1])
                self.entries['title'].delete(0, "end"); self.entries['title'].insert(0, row[2])
                self.entries['author'].delete(0, "end"); self.entries['author'].insert(0, row[3] or "")
                self.combo_cat.set(row[4] or ""); self.combo_sup.set(row[5] or "")
                self.entries['cost'].delete(0, "end"); self.entries['cost'].insert(0, int(row[6]))
                self.entries['sell'].delete(0, "end"); self.entries['sell'].insert(0, int(row[7]))
                self.combo_status.set(row[9])
                self.entries['isbn'].delete(0, "end"); self.entries['isbn'].insert(0, row[10] or "")
                self.entries['year'].delete(0, "end"); self.entries['year'].insert(0, row[11] or "")
                self.entries['pages'].delete(0, "end"); self.entries['pages'].insert(0, row[12] or "")
                self.entries['weight'].delete(0, "end"); self.entries['weight'].insert(0, row[13] or "")
                self.txt_desc.delete("0.0", "end"); self.txt_desc.insert("0.0", row[14] or "")
                self.image_path = row[15] or ""
                if self.image_path and os.path.exists(self.image_path): 
                    self.show_image(self.image_path)
                else: 
                    self.lbl_img.configure(image="", text="No Image")
        except: 
            pass

    def clear_form(self):
        for e in self.entries.values(): e.delete(0, "end")
        self.txt_desc.delete("0.0", "end")
        self.combo_cat.set("")
        self.combo_sup.set("")
        self.image_path = ""
        self.lbl_img.configure(image="", text="Chưa chọn ảnh")
        if hasattr(self, 'selected_id'): del self.selected_id
        if self.tree.selection(): self.tree.selection_remove(self.tree.selection())
