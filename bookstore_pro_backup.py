import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog, simpledialog
import tkinter as tk
import mysql.connector
from PIL import Image, ImageTk
import os
import time
import datetime
import hashlib
import csv

# --- CẤU HÌNH GIAO DIỆN CHUNG ---
ctk.set_appearance_mode("Dark")  # Giao diện tối hiện đại
ctk.set_default_color_theme("blue")  # Màu chủ đạo xanh dương

# =================================================================================
# PHẦN 1: DATABASE MANAGER (GIỮ NGUYÊN LOGIC CŨ)
# =================================================================================
class DBManager:
    def __init__(self, db_name="bookstore_pro"): 
        self.db_config = {
            'host': 'localhost',
            'user': 'root', 
            'password': 'Nhsphu0337843118', # <-- Đảm bảo password đúng
            'database': db_name
        }
        
        try:
            self.conn = mysql.connector.connect(**self.db_config)
            self.cur = self.conn.cursor(buffered=True)
            self.init_schema()
            self.seed_data()
            print("Kết nối MySQL thành công!")
        except mysql.connector.Error as err:
            messagebox.showerror("Lỗi Database", f"Không thể kết nối MySQL.\nChi tiết: {err}")

    def init_schema(self):
        tables = [
            """CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE, password VARCHAR(255), fullname VARCHAR(255), role VARCHAR(50))""",
            "CREATE TABLE IF NOT EXISTS categories (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255) UNIQUE)",
            "CREATE TABLE IF NOT EXISTS suppliers (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255), phone VARCHAR(50), address TEXT)",
            """CREATE TABLE IF NOT EXISTS customers (
                id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(255) NOT NULL, phone VARCHAR(50) UNIQUE,
                email VARCHAR(255), points INT DEFAULT 0, tier VARCHAR(50) DEFAULT 'Normal')""",
            """CREATE TABLE IF NOT EXISTS books (
                id INT AUTO_INCREMENT PRIMARY KEY, sku VARCHAR(50) UNIQUE, isbn VARCHAR(50), title VARCHAR(255) NOT NULL,
                author VARCHAR(255), category_id INT, supplier_id INT, cost_price DECIMAL(15,2), sell_price DECIMAL(15,2),
                stock_quantity INT DEFAULT 0, publish_year INT, page_count INT, weight DECIMAL(10,2),
                description TEXT, image_path TEXT, status VARCHAR(50) DEFAULT 'Đang kinh doanh',
                FOREIGN KEY(category_id) REFERENCES categories(id), FOREIGN KEY(supplier_id) REFERENCES suppliers(id))""",
            """CREATE TABLE IF NOT EXISTS import_tickets (
                id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(50) UNIQUE, supplier_id INT, total_amount DECIMAL(15,2),
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, note TEXT, FOREIGN KEY(supplier_id) REFERENCES suppliers(id))""",
            """CREATE TABLE IF NOT EXISTS import_details (
                id INT AUTO_INCREMENT PRIMARY KEY, ticket_id INT, book_id INT, quantity INT, import_price DECIMAL(15,2),
                FOREIGN KEY(ticket_id) REFERENCES import_tickets(id), FOREIGN KEY(book_id) REFERENCES books(id))""",
            """CREATE TABLE IF NOT EXISTS inventory_logs (
                id INT AUTO_INCREMENT PRIMARY KEY, book_id INT, action_type VARCHAR(50), quantity_change INT,
                current_stock INT, ref_code VARCHAR(50), created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""",
            """CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(50) UNIQUE, customer_id INT NULL, customer_name VARCHAR(255),
                total_amount DECIMAL(15,2), discount DECIMAL(15,2), final_amount DECIMAL(15,2),
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(customer_id) REFERENCES customers(id))""",
            """CREATE TABLE IF NOT EXISTS order_details (
                id INT AUTO_INCREMENT PRIMARY KEY, order_id INT, book_id INT, quantity INT, price DECIMAL(15,2), total DECIMAL(15,2),
                FOREIGN KEY(order_id) REFERENCES orders(id), FOREIGN KEY(book_id) REFERENCES books(id))"""
        ]
        for sql in tables: self.cur.execute(sql)
        self.conn.commit()

    def seed_data(self):
        self.cur.execute("SELECT * FROM users WHERE username='admin'")
        if not self.cur.fetchone():
            users_data = [("admin", hashlib.sha256("123456".encode()).hexdigest(), "Administrator", "admin")]
            self.cur.executemany("INSERT INTO users (username, password, fullname, role) VALUES (%s, %s, %s, %s)", users_data)
        self.cur.execute("SELECT * FROM categories")
        if not self.cur.fetchone():
            self.cur.executemany("INSERT INTO categories (name) VALUES (%s)", [("Tiểu thuyết",), ("Kinh tế",), ("Công nghệ",), ("Thiếu nhi",), ("Văn học",)])
        self.conn.commit()

    # --- USER & AUTH ---
    def login(self, username, password):
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        self.cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, pw_hash))
        return self.cur.fetchone()
    def get_users(self): self.cur.execute("SELECT id, username, fullname, role FROM users"); return self.cur.fetchall()
    def add_user(self, u, p, n, r):
        try:
            self.cur.execute("INSERT INTO users (username, password, fullname, role) VALUES (%s,%s,%s,%s)", (u, hashlib.sha256(p.encode()).hexdigest(), n, r))
            self.conn.commit(); return True, "OK"
        except: return False, "Lỗi"
    def delete_user(self, uid):
        if uid==1: return False,"Admin gốc"; 
        try: self.cur.execute("DELETE FROM users WHERE id=%s",(uid,)); self.conn.commit(); return True,"OK"
        except: return False,"Lỗi"

    # --- BOOK ---
    def add_book(self, data):
        try:
            self.cur.execute("""INSERT INTO books (sku, isbn, title, author, category_id, supplier_id, cost_price, sell_price, 
            publish_year, page_count, weight, description, image_path, status, stock_quantity) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 0)""", data)
            self.conn.commit(); return True, "Thêm thành công"
        except Exception as e: return False, str(e)
    def update_book(self, id, data):
        try:
            self.cur.execute("""UPDATE books SET sku=%s, isbn=%s, title=%s, author=%s, category_id=%s, supplier_id=%s,
            cost_price=%s, sell_price=%s, publish_year=%s, page_count=%s, weight=%s, description=%s, image_path=%s, status=%s WHERE id=%s""", (*data, id))
            self.conn.commit(); return True
        except: return False
    def delete_book(self, id):
        try: self.cur.execute("DELETE FROM books WHERE id=%s", (id,)); self.conn.commit(); return True
        except: return False
    def get_books_full_info(self, k=""):
        q = """SELECT b.id, b.sku, b.title, b.author, c.name, s.name, b.cost_price, b.sell_price, b.stock_quantity, b.status,
               b.isbn, b.publish_year, b.page_count, b.weight, b.description, b.image_path FROM books b 
               LEFT JOIN categories c ON b.category_id=c.id LEFT JOIN suppliers s ON b.supplier_id=s.id WHERE b.title LIKE %s OR b.sku LIKE %s"""
        self.cur.execute(q, ('%'+k+'%', '%'+k+'%')); return self.cur.fetchall()
    def get_categories(self): self.cur.execute("SELECT id, name FROM categories"); return self.cur.fetchall()
    def get_suppliers(self): self.cur.execute("SELECT id, name FROM suppliers"); return self.cur.fetchall()
    def get_suppliers_full(self): self.cur.execute("SELECT * FROM suppliers"); return self.cur.fetchall()

    # --- INVENTORY ---
    def get_books_simple(self): self.cur.execute("SELECT id, sku, title, cost_price FROM books WHERE status='Đang kinh doanh'"); return self.cur.fetchall()
    def create_import_ticket(self, sid, items, note=""):
        try:
            code = f"IMP{int(time.time())}"; total = sum(q*p for _,q,p in items)
            self.cur.execute("INSERT INTO import_tickets (code, supplier_id, total_amount, note) VALUES (%s,%s,%s,%s)", (code, sid, total, note))
            tid = self.cur.lastrowid
            for bid, qty, price in items:
                self.cur.execute("INSERT INTO import_details (ticket_id, book_id, quantity, import_price) VALUES (%s,%s,%s,%s)", (tid, bid, qty, price))
                self.cur.execute("UPDATE books SET stock_quantity=stock_quantity+%s, cost_price=%s WHERE id=%s", (qty, price, bid))
                self.cur.execute("SELECT stock_quantity FROM books WHERE id=%s", (bid,))
                curr = self.cur.fetchone()[0]
                self.cur.execute("INSERT INTO inventory_logs (book_id, action_type, quantity_change, current_stock, ref_code) VALUES (%s,'IMPORT',%s,%s,%s)",(bid, qty, curr, code))
            self.conn.commit(); return True, code
        except Exception as e: self.conn.rollback(); return False, str(e)
    def get_inventory_logs(self):
        self.cur.execute("SELECT l.created_date, l.ref_code, b.title, l.action_type, l.quantity_change, l.current_stock FROM inventory_logs l JOIN books b ON l.book_id=b.id ORDER BY l.created_date DESC")
        return self.cur.fetchall()

    # --- SUPPLIER ---
    def add_supplier(self, n, p, a):
        try: self.cur.execute("INSERT INTO suppliers (name, phone, address) VALUES (%s,%s,%s)", (n,p,a)); self.conn.commit(); return True, "OK"
        except Exception as e: return False, str(e)
    def update_supplier(self, id, n, p, a):
        try: self.cur.execute("UPDATE suppliers SET name=%s, phone=%s, address=%s WHERE id=%s", (n,p,a,id)); self.conn.commit(); return True
        except: return False
    def delete_supplier(self, id):
        try: self.cur.execute("DELETE FROM suppliers WHERE id=%s", (id,)); self.conn.commit(); return True, "OK"
        except Exception as e: return False, str(e)
    def get_supplier_history(self, sid):
        self.cur.execute("SELECT code, created_date, total_amount, note FROM import_tickets WHERE supplier_id=%s ORDER BY created_date DESC", (sid,))
        return self.cur.fetchall()

    # --- POS ---
    def create_order(self, cid, cname, items, discount=0):
        try:
            total = sum(q*p for _,q,p in items); final = total - discount; code = f"HD{int(time.time())}"
            self.cur.execute("INSERT INTO orders (code, customer_id, customer_name, total_amount, discount, final_amount) VALUES (%s,%s,%s,%s,%s,%s)", (code, cid, cname, total, discount, final))
            oid = self.cur.lastrowid
            for bid, qty, price in items:
                self.cur.execute("SELECT stock_quantity FROM books WHERE id=%s", (bid,)); curr = self.cur.fetchone()[0]
                if curr < qty: raise Exception(f"Sách ID {bid} thiếu hàng")
                self.cur.execute("INSERT INTO order_details (order_id, book_id, quantity, price, total) VALUES (%s,%s,%s,%s,%s)", (oid, bid, qty, price, qty*price))
                self.cur.execute("UPDATE books SET stock_quantity=%s WHERE id=%s", (curr-qty, bid))
                self.cur.execute("INSERT INTO inventory_logs (book_id, action_type, quantity_change, current_stock, ref_code) VALUES (%s,'EXPORT_SALE',%s,%s,%s)", (bid, -qty, curr-qty, code))
            if cid:
                pts = int(final/10000)
                if pts > 0:
                    self.cur.execute("UPDATE customers SET points=points+%s WHERE id=%s", (pts, cid))
                    self.cur.execute("SELECT points FROM customers WHERE id=%s", (cid,)); new_pts = self.cur.fetchone()[0]
                    tier = "VIP" if new_pts >= 500 else ("Silver" if new_pts >= 100 else "Normal")
                    self.cur.execute("UPDATE customers SET tier=%s WHERE id=%s", (tier, cid))
            self.conn.commit(); return True, code
        except Exception as e: self.conn.rollback(); return False, str(e)
    def get_book_by_sku_or_name(self, k):
        self.cur.execute("SELECT id, sku, title, sell_price, stock_quantity FROM books WHERE (sku=%s OR title LIKE %s) AND status='Đang kinh doanh'", (k, f"%{k}%"))
        return self.cur.fetchall()
    def get_order_details_by_code(self, code):
        self.cur.execute("SELECT b.title, od.quantity, od.price, od.total FROM order_details od JOIN orders o ON od.order_id=o.id JOIN books b ON od.book_id=b.id WHERE o.code=%s", (code,))
        return self.cur.fetchall()

    # --- CRM ---
    def add_customer(self, n, p, e):
        try: self.cur.execute("INSERT INTO customers (name, phone, email) VALUES (%s,%s,%s)", (n,p,e)); self.conn.commit(); return True, "OK"
        except Exception as err: return False, str(err)
    def update_customer(self, id, n, p, e):
        try: self.cur.execute("UPDATE customers SET name=%s, phone=%s, email=%s WHERE id=%s", (n,p,e,id)); self.conn.commit(); return True, "OK"
        except Exception as err: return False, str(err)
    def get_customers(self, k=""): self.cur.execute("SELECT * FROM customers WHERE name LIKE %s OR phone LIKE %s", ('%'+k+'%', '%'+k+'%')); return self.cur.fetchall()
    def get_customer_by_phone(self, p): self.cur.execute("SELECT * FROM customers WHERE phone=%s", (p,)); return self.cur.fetchone()
    def get_customer_history(self, cid): self.cur.execute("SELECT code, created_date, final_amount FROM orders WHERE customer_id=%s ORDER BY created_date DESC", (cid,)); return self.cur.fetchall()

    # --- REPORT ---
    def get_revenue_stats(self): self.cur.execute("SELECT date(created_date), COUNT(id), SUM(final_amount) FROM orders GROUP BY date(created_date) ORDER BY date(created_date) DESC"); return self.cur.fetchall()
    def get_best_sellers(self): self.cur.execute("SELECT b.title, SUM(od.quantity) as tq, SUM(od.total) as tr FROM order_details od JOIN books b ON od.book_id=b.id GROUP BY od.book_id ORDER BY tq DESC LIMIT 10"); return self.cur.fetchall()
    def get_low_stock(self): self.cur.execute("SELECT sku, title, stock_quantity FROM books WHERE stock_quantity < 10 AND status='Đang kinh doanh' ORDER BY stock_quantity ASC"); return self.cur.fetchall()

    def get_orders_by_date(self, date_str):
        """Lấy danh sách các đơn hàng trong một ngày cụ thể"""
        # Ép kiểu về string cho chắc chắn để tránh lỗi format
        date_val = str(date_str) 
        query = """
            SELECT code, customer_name, total_amount, discount, final_amount, created_date 
            FROM orders 
            WHERE DATE(created_date) = %s 
            ORDER BY created_date DESC
        """
        self.cur.execute(query, (date_val,))
        return self.cur.fetchall()

    def get_book_sales_history(self, title):
        """Lấy lịch sử bán của một cuốn sách cụ thể"""
        query = """
            SELECT o.created_date, o.code, o.customer_name, od.quantity, od.price 
            FROM order_details od
            JOIN orders o ON od.order_id = o.id
            JOIN books b ON od.book_id = b.id
            WHERE b.title = %s
            ORDER BY o.created_date DESC
        """
        self.cur.execute(query, (title,))
        return self.cur.fetchall()
    
    # --- Thêm vào trong class DBManager ---
    def get_order_details_by_code(self, code):
        """Lấy chi tiết các món hàng trong một mã hóa đơn"""
        query = """
            SELECT b.title, od.quantity, od.price, od.total 
            FROM order_details od
            JOIN orders o ON od.order_id = o.id
            JOIN books b ON od.book_id = b.id
            WHERE o.code = %s
        """
        self.cur.execute(query, (str(code),))
        return self.cur.fetchall()
# =================================================================================
# HELPER: CẤU HÌNH TREEVIEW ĐẸP
# =================================================================================
def setup_treeview_style():
    style = ttk.Style()
    style.theme_use("clam")
    
    # Màu sắc cho Treeview ở chế độ Dark
    bg_color = "#2b2b2b"
    fg_color = "white"
    select_bg = "#1f6aa5"
    
    style.configure("Treeview",
                    background=bg_color,
                    foreground=fg_color,
                    fieldbackground=bg_color,
                    rowheight=30,  # Tăng chiều cao dòng
                    font=("Arial", 11))
    
    style.configure("Treeview.Heading",
                    background="#1a1a1a",
                    foreground="white",
                    font=("Arial", 11, "bold"),
                    relief="flat")
    
    style.map("Treeview", background=[('selected', select_bg)])

    # Thêm vào trong class DBManager (đặt ở cuối class cũng được)

    def get_orders_by_date(self, date_str):
        """Lấy danh sách các đơn hàng trong một ngày cụ thể"""
        query = """
            SELECT code, customer_name, total_amount, discount, final_amount, created_date 
            FROM orders 
            WHERE DATE(created_date) = %s 
            ORDER BY created_date DESC
        """
        self.cur.execute(query, (date_str,))
        return self.cur.fetchall()

    def get_book_sales_history(self, title):
        """Lấy lịch sử bán của một cuốn sách cụ thể"""
        query = """
            SELECT o.created_date, o.code, o.customer_name, od.quantity, od.price 
            FROM order_details od
            JOIN orders o ON od.order_id = o.id
            JOIN books b ON od.book_id = b.id
            WHERE b.title = %s
            ORDER BY o.created_date DESC
        """
        self.cur.execute(query, (title,))
        return self.cur.fetchall()

# =================================================================================
# PHẦN 2: GUI - QUẢN LÝ SÁCH (ĐÃ SỬA LỖI GIAO DIỆN BỊ ĐÈ)
# =================================================================================
class BookTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.image_path = ""
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # Cấu hình lưới chính: Cột 0 (Form) cố định hoặc nhỏ hơn, Cột 1 (Bảng) giãn nở
        self.grid_columnconfigure(0, weight=0) # Form bên trái không cần giãn quá mức
        self.grid_columnconfigure(1, weight=1) # Bảng bên phải giãn hết cỡ
        self.grid_rowconfigure(0, weight=1)

        # --- 1. FORM CONTAINER (Bên trái) ---
        # Tăng width lên 480 để thoải mái hơn
        left_frame = ctk.CTkFrame(self, width=480, corner_radius=0)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 2))
        left_frame.grid_propagate(False) # Giữ cố định kích thước khung trái, không bị co lại

        # Tiêu đề Form
        ctk.CTkLabel(left_frame, text="THÔNG TIN SÁCH", font=("Arial", 18, "bold")).pack(pady=(15, 10))

        # Vùng cuộn (Scrollable Frame)
        self.scrollable_form = ctk.CTkScrollableFrame(left_frame, label_text="Nhập liệu")
        self.scrollable_form.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.entries = {}

        # --- Helper tạo Input thông minh ---
        def create_group_frame(parent):
            """Tạo khung nhóm có cấu hình cột sẵn để không bị lệch"""
            fr = ctk.CTkFrame(parent, fg_color="transparent")
            fr.pack(fill="x", pady=5)
            # Cấu hình: Cột 0 (Label) fix, Cột 1 (Input) giãn, Cột 2 (Spacer), Cột 3 (Label) fix, Cột 4 (Input) giãn
            fr.grid_columnconfigure(1, weight=1)
            fr.grid_columnconfigure(4, weight=1)
            return fr

        def add_field(parent, lbl_text, key, row, col_idx, colspan=1):
            """Hàm thêm trường dữ liệu tự động căn chỉnh"""
            # Xác định vị trí cột dựa trên col_idx (0 là cặp trái, 1 là cặp phải)
            # Nếu col_idx = 0 -> Label ở cột 0, Entry ở cột 1
            # Nếu col_idx = 1 -> Label ở cột 3, Entry ở cột 4
            lbl_col = 0 if col_idx == 0 else 3
            ent_col = 1 if col_idx == 0 else 4
            
            ctk.CTkLabel(parent, text=lbl_text, anchor="w").grid(row=row, column=lbl_col, sticky="w", padx=(5, 5), pady=5)
            
            e = ctk.CTkEntry(parent)
            # Nếu colspan > 1 (ví dụ tên sách dài), cho giãn qua các cột còn lại
            real_colspan = 1
            if colspan > 1:
                real_colspan = 4 # Chiếm hết chiều ngang
            
            e.grid(row=row, column=ent_col, columnspan=real_colspan, sticky="ew", padx=(0, 5), pady=5)
            self.entries[key] = e
            return e

        # === GROUP 1: CƠ BẢN ===
        grp_basic = create_group_frame(self.scrollable_form)
        
        # Dòng 0: SKU và ISBN
        add_field(grp_basic, "SKU (*)", "sku", 0, 0)
        add_field(grp_basic, "ISBN", "isbn", 0, 1)

        # Dòng 1: Tên Sách (Chiếm hết dòng)
        ctk.CTkLabel(grp_basic, text="Tên Sách (*)", anchor="w").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.entries['title'] = ctk.CTkEntry(grp_basic)
        self.entries['title'].grid(row=1, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        # Dòng 2: Tác giả và Thể loại
        add_field(grp_basic, "Tác giả", "author", 2, 0)
        
        ctk.CTkLabel(grp_basic, text="Thể loại").grid(row=2, column=3, sticky="w", padx=5)
        self.combo_cat = ctk.CTkComboBox(grp_basic, state="readonly")
        self.combo_cat.grid(row=2, column=4, sticky="ew", padx=(0, 5), pady=5)

        # === GROUP 2: KINH DOANH ===
        grp_biz = create_group_frame(self.scrollable_form)
        
        # Dòng 0: Giá nhập và Giá bán
        add_field(grp_biz, "Giá Nhập", "cost", 0, 0)
        add_field(grp_biz, "Giá Bán", "sell", 0, 1)
        
        # Dòng 1: Nhà cung cấp (Cho nằm riêng 1 dòng hoặc bên trái để rộng chỗ)
        ctk.CTkLabel(grp_biz, text="Nhà CC").grid(row=1, column=0, sticky="w", padx=5)
        self.combo_sup = ctk.CTkComboBox(grp_biz, state="readonly")
        self.combo_sup.grid(row=1, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        # Dòng 2: Trạng thái
        ctk.CTkLabel(grp_biz, text="Trạng thái").grid(row=2, column=0, sticky="w", padx=5)
        self.combo_status = ctk.CTkComboBox(grp_biz, values=["Đang kinh doanh", "Ngừng kinh doanh"], state="readonly")
        self.combo_status.set("Đang kinh doanh")
        self.combo_status.grid(row=2, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)

        # === GROUP 3: CHI TIẾT ===
        grp_det = create_group_frame(self.scrollable_form)
        
        # Dòng 0: Năm XB và Số trang
        add_field(grp_det, "Năm XB", "year", 0, 0)
        add_field(grp_det, "Số trang", "pages", 0, 1)
        
        # Dòng 1: Cân nặng
        add_field(grp_det, "Nặng (g)", "weight", 1, 0)
        
        # Dòng 2: Mô tả (Text box lớn)
        ctk.CTkLabel(grp_det, text="Mô tả").grid(row=2, column=0, sticky="nw", padx=5, pady=5)
        self.txt_desc = ctk.CTkTextbox(grp_det, height=80)
        self.txt_desc.grid(row=2, column=1, columnspan=4, sticky="ew", padx=(0, 5), pady=5)
        
        # Dòng 3: Hình ảnh
        ctk.CTkButton(grp_det, text="📂 Ảnh Bìa", command=self.choose_image, width=80).grid(row=3, column=0, padx=5, pady=10)
        self.lbl_img = ctk.CTkLabel(grp_det, text="Chưa chọn ảnh", text_color="gray")
        self.lbl_img.grid(row=3, column=1, columnspan=3, sticky="w", padx=5)

        # Button Box (Nút chức năng)
        btn_box = ctk.CTkFrame(left_frame, fg_color="transparent")
        btn_box.pack(fill="x", padx=10, pady=10)
        
        # Chia Grid cho nút bấm đều nhau
        btn_box.grid_columnconfigure((0,1,2,3), weight=1)
        
        ctk.CTkButton(btn_box, text="Lưu Mới", command=self.save_book, fg_color="#10b981").grid(row=0, column=0, padx=2, sticky="ew")
        ctk.CTkButton(btn_box, text="Cập nhật", command=self.update_book, fg_color="#3b82f6").grid(row=0, column=1, padx=2, sticky="ew")
        ctk.CTkButton(btn_box, text="Clear", command=self.clear_form, fg_color="gray").grid(row=0, column=3, padx=2, sticky="ew")

        # --- 2. LIST CONTAINER (Bên phải) ---
        right_frame = ctk.CTkFrame(self, corner_radius=0)
        right_frame.grid(row=0, column=1, sticky="nsew")
        
        # Search Bar
        search_fr = ctk.CTkFrame(right_frame)
        search_fr.pack(fill="x", padx=10, pady=10)
        
        self.entry_search = ctk.CTkEntry(search_fr, placeholder_text="Nhập từ khóa tìm kiếm (Tên, SKU)...", height=35)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(0,5))
        self.entry_search.bind("<Return>", lambda e: self.load_data()) # Enter để tìm
        
        ctk.CTkButton(search_fr, text="Tìm kiếm", width=80, height=35, command=self.load_data).pack(side="left")

        # Treeview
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

    # --- Các hàm logic giữ nguyên ---
    def choose_image(self):
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg")])
        if p: self.image_path = p; self.show_image(p)

    def show_image(self, p):
        try:
            img = Image.open(p).resize((80, 80))
            self.photo = ImageTk.PhotoImage(img)
            self.lbl_img.configure(image=self.photo, text="")
        except: self.lbl_img.configure(image="", text="Lỗi Ảnh")

    def get_form_data(self):
        sku = self.entries['sku'].get(); title = self.entries['title'].get()
        if not sku or not title: return None
        cat_id = next((i for i, n in self.cats if n == self.combo_cat.get()), None)
        sup_id = next((i for i, n in self.sups if n == self.combo_sup.get()), None)
        try:
            cost = float(self.entries['cost'].get() or 0); sell = float(self.entries['sell'].get() or 0)
            w = float(self.entries['weight'].get() or 0); y = int(self.entries['year'].get() or 0)
            pg = int(self.entries['pages'].get() or 0)
        except: messagebox.showwarning("Lỗi", "Số liệu không hợp lệ (Phải là số)"); return None
        return (sku, self.entries['isbn'].get(), title, self.entries['author'].get(), cat_id, sup_id, cost, sell, y, pg, w, self.txt_desc.get("0.0", "end").strip(), self.image_path, self.combo_status.get())

    def save_book(self):
        d = self.get_form_data()
        if d:
            ok, msg = self.db.add_book(d)
            if ok: messagebox.showinfo("Thành công", msg); self.load_data(); self.clear_form()
            else: messagebox.showerror("Lỗi", msg)

    def update_book(self):
        if hasattr(self, 'selected_id'):
            d = self.get_form_data()
            if d and self.db.update_book(self.selected_id, d): 
                messagebox.showinfo("Thành công", "Đã cập nhật sách"); self.load_data()

    def load_data(self):
        self.cats = self.db.get_categories(); self.sups = self.db.get_suppliers()
        self.combo_cat.configure(values = [c[1] for c in self.cats])
        self.combo_sup.configure(values = [s[1] for s in self.sups])
        
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.db.get_books_full_info(self.entry_search.get()):
            self.tree.insert("", "end", values=(r[0], r[1], r[2], r[4], "{:,.0f}".format(r[7]), r[8], r[9]))

    def on_select(self, event):
        try:
            item = self.tree.selection()[0]; bid = self.tree.item(item, "values")[0]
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
                self.image_path = row[15] or ""; 
                if self.image_path and os.path.exists(self.image_path): self.show_image(self.image_path)
                else: self.lbl_img.configure(image="", text="No Image")
        except: pass

    def clear_form(self):
        for e in self.entries.values(): e.delete(0, "end")
        self.txt_desc.delete("0.0", "end"); self.combo_cat.set(""); self.combo_sup.set("")
        self.image_path = ""; self.lbl_img.configure(image="", text="Chưa chọn ảnh")
        if hasattr(self, 'selected_id'): del self.selected_id
        if self.tree.selection(): self.tree.selection_remove(self.tree.selection())

# =================================================================================
# PHẦN 3: KHO HÀNG (GIAO DIỆN TAB)
# =================================================================================
class WarehouseTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db = db; self.cart = []; self.setup_ui()
    def setup_ui(self):
        # Sử dụng CTkTabview cho đẹp hơn Notebook cũ
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabview.add("Nhập Hàng"); self.tabview.add("Lịch Sử Kho")
        
        # --- TAB NHẬP HÀNG ---
        fr_imp = self.tabview.tab("Nhập Hàng")
        fr_imp.grid_columnconfigure(0, weight=1); fr_imp.grid_columnconfigure(1, weight=2)
        fr_imp.grid_rowconfigure(0, weight=1)

        # Left Control
        ctrl_panel = ctk.CTkFrame(fr_imp)
        ctrl_panel.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        
        ctk.CTkLabel(ctrl_panel, text="TẠO PHIẾU NHẬP", font=("Arial", 14, "bold")).pack(pady=10)
        
        ctk.CTkLabel(ctrl_panel, text="Nhà cung cấp:").pack(anchor="w", padx=10)
        self.cb_sup = ctk.CTkComboBox(ctrl_panel, width=280); self.cb_sup.pack(padx=10, pady=5)
        
        ctk.CTkLabel(ctrl_panel, text="Chọn Sách:").pack(anchor="w", padx=10)
        self.cb_book = ctk.CTkComboBox(ctrl_panel, width=280); self.cb_book.pack(padx=10, pady=5)
        self.cb_book.bind("<<ComboboxSelected>>", self.on_book_select)
        
        grid_inp = ctk.CTkFrame(ctrl_panel, fg_color="transparent")
        grid_inp.pack(fill="x", padx=10, pady=5)
        ctk.CTkLabel(grid_inp, text="Số lượng:").grid(row=0, column=0, padx=5)
        self.ent_qty = ctk.CTkEntry(grid_inp, width=80); self.ent_qty.grid(row=0, column=1, padx=5)
        ctk.CTkLabel(grid_inp, text="Giá nhập:").grid(row=0, column=2, padx=5)
        self.ent_price = ctk.CTkEntry(grid_inp, width=100); self.ent_price.grid(row=0, column=3, padx=5)
        
        ctk.CTkButton(ctrl_panel, text="⬇ Thêm vào phiếu", command=self.add_cart).pack(fill="x", padx=10, pady=15)
        ctk.CTkLabel(ctrl_panel, text="Ghi chú phiếu:").pack(anchor="w", padx=10)
        self.ent_note = ctk.CTkEntry(ctrl_panel); self.ent_note.pack(fill="x", padx=10, pady=5)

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
        ctl = ctk.CTkFrame(fr_hist); ctl.pack(fill="x", pady=5)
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
        except: messagebox.showwarning("Lỗi", "Số liệu sai"); return
        b = self.map_book[v]; tot = q*p
        self.cart.append((b[0], b[1], b[2], q, p, tot))
        self.tr_cart.insert("", "end", values=(b[1], b[2], q, "{:,.0f}".format(p), "{:,.0f}".format(tot)))
        self.lbl_tot.configure(text=f"Tổng tiền: {sum(x[5] for x in self.cart):,.0f} VND")
        self.ent_qty.delete(0, "end"); self.cb_book.set("")
    def del_row(self):
        s = self.tr_cart.selection()
        if s:
            idx = self.tr_cart.index(s[0]); self.tr_cart.delete(s[0]); self.cart.pop(idx)
            self.lbl_tot.configure(text=f"Tổng tiền: {sum(x[5] for x in self.cart):,.0f} VND")
    def save_ticket(self):
        s_val = self.cb_sup.get()
        if not s_val or not self.cart: messagebox.showwarning("Lỗi", "Thiếu dữ liệu"); return
        sup_id = int(s_val.split(" - ")[0])
        items = [(x[0], x[3], x[4]) for x in self.cart]
        ok, msg = self.db.create_import_ticket(sup_id, items, self.ent_note.get())
        if ok:
            messagebox.showinfo("OK", msg); self.cart = []; self.ent_note.delete(0, "end")
            for i in self.tr_cart.get_children(): self.tr_cart.delete(i)
            self.lbl_tot.configure(text="Tổng: 0 VND"); self.load_hist()
        else: messagebox.showerror("Lỗi", msg)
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
                    for item in self.tr_log.get_children(): writer.writerow(self.tr_log.item(item)["values"])
                messagebox.showinfo("OK", "Xuất file thành công")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

# =================================================================================
# PHẦN 4: POS - BÁN HÀNG (LAYOUT RÕ RÀNG)
# =================================================================================
class POSTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db = db; self.cart_items = {}; self.setup_ui()
    def setup_ui(self):
        # Chia layout 60% (List) - 40% (Cart)
        self.grid_columnconfigure(0, weight=6); self.grid_columnconfigure(1, weight=4)
        self.grid_rowconfigure(0, weight=1)
        
        # --- LEFT: DANH SÁCH SẢN PHẨM ---
        left = ctk.CTkFrame(self, corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew", padx=(0,2))
        
        # Search Box
        srch = ctk.CTkFrame(left, fg_color="transparent")
        srch.pack(fill="x", padx=10, pady=10)
        self.ent_search = ctk.CTkEntry(srch, placeholder_text="Nhập tên sách hoặc SKU...", height=40, font=("Arial", 14))
        self.ent_search.pack(side="left", fill="x", expand=True, padx=(0,5))
        self.ent_search.bind("<Return>", self.quick_add_by_search)
        ctk.CTkButton(srch, text="🔎", width=50, height=40, command=self.load_books).pack(side="left")

        # Product Table
        cols = ("sku", "title", "price", "stock")
        self.tree_prod = ttk.Treeview(left, columns=cols, show="headings")
        self.tree_prod.heading("sku", text="SKU"); self.tree_prod.column("sku", width=80)
        self.tree_prod.heading("title", text="Tên Sách"); self.tree_prod.column("title", width=250)
        self.tree_prod.heading("price", text="Giá"); self.tree_prod.column("price", width=80)
        self.tree_prod.heading("stock", text="Tồn"); self.tree_prod.column("stock", width=50)
        self.tree_prod.pack(fill="both", expand=True, padx=10, pady=(0,10))
        self.tree_prod.bind("<Double-1>", self.add_to_cart_click)

        # --- RIGHT: GIỎ HÀNG & THANH TOÁN ---
        right = ctk.CTkFrame(self, corner_radius=0, fg_color="#1e1e1e") # Màu nền hơi khác để nổi bật
        right.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(right, text="HÓA ĐƠN", font=("Arial", 18, "bold")).pack(pady=15)
        
        # Cart Table
        c_cols = ("title", "qty", "price", "total")
        self.tree_cart = ttk.Treeview(right, columns=c_cols, show="headings", height=12)
        self.tree_cart.heading("title", text="Mặt hàng"); self.tree_cart.column("title", width=150)
        self.tree_cart.heading("qty", text="SL"); self.tree_cart.column("qty", width=40)
        self.tree_cart.heading("price", text="Đơn giá"); self.tree_cart.column("price", width=80)
        self.tree_cart.heading("total", text="Tiền"); self.tree_cart.column("total", width=90)
        self.tree_cart.pack(fill="both", expand=True, padx=10)

        # Actions
        act = ctk.CTkFrame(right, fg_color="transparent")
        act.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(act, text="➕", width=40, command=lambda: self.adjust_qty(1)).pack(side="left", padx=2)
        ctk.CTkButton(act, text="➖", width=40, command=lambda: self.adjust_qty(-1)).pack(side="left", padx=2)
        ctk.CTkButton(act, text="🗑️ Xóa", width=60, fg_color="red", command=self.remove_item).pack(side="right")

        # Customer & Pay Info
        info = ctk.CTkFrame(right, fg_color="#2b2b2b")
        info.pack(fill="x", padx=10, pady=10)
        
        # Customer Search
        cust_row = ctk.CTkFrame(info, fg_color="transparent")
        cust_row.pack(fill="x", pady=5)
        self.ent_phone_search = ctk.CTkEntry(cust_row, placeholder_text="SĐT Khách...", width=150)
        self.ent_phone_search.pack(side="left", padx=5)
        ctk.CTkButton(cust_row, text="Tìm KH", width=60, command=self.find_customer).pack(side="left")
        self.lbl_cust_name = ctk.CTkLabel(cust_row, text="Khách vãng lai", font=("Arial", 11, "bold"))
        self.lbl_cust_name.pack(side="right", padx=10)
        self.current_customer_id = None

        # Discount
        disc_row = ctk.CTkFrame(info, fg_color="transparent")
        disc_row.pack(fill="x", pady=5)
        ctk.CTkLabel(disc_row, text="Giảm giá (%/VND):").pack(side="left", padx=5)
        self.ent_discount = ctk.CTkEntry(disc_row, width=100); self.ent_discount.insert(0, "0")
        self.ent_discount.pack(side="right", padx=10)
        self.ent_discount.bind("<KeyRelease>", self.update_totals)

        # Totals
        self.lbl_subtotal = ctk.CTkLabel(right, text="Tạm tính: 0", anchor="e")
        self.lbl_subtotal.pack(fill="x", padx=20)
        
        self.lbl_final = ctk.CTkLabel(right, text="0 VND", font=("Arial", 24, "bold"), text_color="#4ade80", anchor="e")
        self.lbl_final.pack(fill="x", padx=20, pady=(0, 10))

        # Pay Button
        ctk.CTkButton(right, text="THANH TOÁN (F5)", command=self.checkout, height=50, font=("Arial", 14, "bold"), fg_color="green", hover_color="#22c55e").pack(fill="x", padx=10, pady=(0, 20))

    def load_books(self):
        for i in self.tree_prod.get_children(): self.tree_prod.delete(i)
        for b in self.db.get_book_by_sku_or_name(self.ent_search.get()):
            self.tree_prod.insert("", "end", values=(b[1], b[2], "{:,.0f}".format(b[3]), b[4]), tags=(b[0],))
    def quick_add_by_search(self, event):
        k = self.ent_search.get()
        if not k: return
        books = self.db.get_book_by_sku_or_name(k)
        if len(books)==1: self.add_item_logic(books[0]); self.ent_search.delete(0, "end")
        else: self.load_books()
    def add_to_cart_click(self, e):
        try:
            item = self.tree_prod.selection()[0]; sku = self.tree_prod.item(item, "values")[0]
            book = self.db.get_book_by_sku_or_name(sku)[0]; self.add_item_logic(book)
        except: pass

    def add_item_logic(self, row):
        # row bao gồm: (id, sku, title, price, stock)
        # SỬA LỖI TẠI ĐÂY: Ép kiểu price sang float ngay lập tức
        bid, sku, title, price_decimal, stock = row
        price = float(price_decimal) 

        if stock <= 0: 
            messagebox.showwarning("Hết hàng", f"'{title}' đã hết."); return
        
        if bid in self.cart_items:
            if self.cart_items[bid]['qty'] + 1 > stock: 
                messagebox.showwarning("Kho", "Hết tồn kho!"); return
            self.cart_items[bid]['qty'] += 1
        else: 
            self.cart_items[bid] = {'sku': sku, 'title': title, 'price': price, 'qty': 1, 'stock': stock}
        
        self.render_cart()
    def adjust_qty(self, d):
        try:
            s = self.tree_cart.selection()[0]; idx = self.tree_cart.index(s)
            bid = list(self.cart_items.keys())[idx]
            nq = self.cart_items[bid]['qty'] + d
            if nq > 0 and nq <= self.cart_items[bid]['stock']: self.cart_items[bid]['qty'] = nq; self.render_cart()
        except: pass
    def remove_item(self):
        try:
            s = self.tree_cart.selection()[0]; idx = self.tree_cart.index(s)
            del self.cart_items[list(self.cart_items.keys())[idx]]; self.render_cart()
        except: pass
    def render_cart(self):
        for i in self.tree_cart.get_children(): self.tree_cart.delete(i)
        sub = 0
        for bid, i in self.cart_items.items():
            tot = i['qty']*i['price']; sub+=tot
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
        if not p: self.current_customer_id=None; self.lbl_cust_name.configure(text="Khách vãng lai"); return
        c = self.db.get_customer_by_phone(p)
        if c: 
            self.current_customer_id = c[0]
            self.lbl_cust_name.configure(text=f"{c[1]} ({c[5]})")
        else:
            if messagebox.askyesno("Tìm", "Chưa có KH này. Tạo mới?"):
                n = simpledialog.askstring("Tên", "Nhập tên KH:")
                if n: self.db.add_customer(n, p, ""); self.find_customer()
    def checkout(self):
        if not self.cart_items: return
        sub = float(self.lbl_subtotal.cget("text").replace("Tạm tính: ","").replace(",",""))
        disc = self.get_discount_value(sub)
        cn = self.lbl_cust_name.cget("text").split(" (")[0]
        if messagebox.askyesno("Thanh toán", f"Tổng: {sub-disc:,.0f} VND?"):
            ok, code = self.db.create_order(self.current_customer_id, cn, [(bid, i['qty'], i['price']) for bid, i in self.cart_items.items()], disc)
            if ok:
                messagebox.showinfo("OK", "Thanh toán thành công!"); self.print_receipt(code, cn, disc)
                self.cart_items={}; self.render_cart(); self.load_books()
            else: messagebox.showerror("Lỗi", code)
    def print_receipt(self, code, cname, disc):
        try:
            with open(f"HD_{code}.txt", "w", encoding="utf-8") as f:
                f.write(f"HOA DON: {code}\nKH: {cname}\n")
                f.write("-" * 30 + "\n")
                tot=0
                for _, i in self.cart_items.items():
                    t = i['qty']*i['price']; tot+=t
                    f.write(f"{i['title']} x{i['qty']} : {t:,.0f}\n")
                f.write("-" * 30 + "\n")
                f.write(f"GIAM: {disc:,.0f}\nTONG: {tot-disc:,.0f} VND\n")
            os.startfile(f"HD_{code}.txt")
        except: pass

# =================================================================================
# CÁC TAB CÒN LẠI (NCC, CRM, USER, REPORT)
# =================================================================================
class SupplierTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db=db; self.setup_ui(); self.load_data()
    def setup_ui(self):
        self.grid_columnconfigure(0, weight=1); self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        left = ctk.CTkFrame(self); left.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        ctk.CTkLabel(left, text="DANH SÁCH NCC", font=("Arial", 14, "bold")).pack(pady=5)
        self.tree = ttk.Treeview(left, columns=("id","n","p"), show="headings")
        self.tree.heading("n", text="Tên NCC"); self.tree.column("n", width=150)
        self.tree.heading("p", text="SĐT"); self.tree.column("p", width=100)
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        
        right = ctk.CTkFrame(self); right.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        ctk.CTkLabel(right, text="THÔNG TIN CHI TIẾT", font=("Arial", 14, "bold")).pack(pady=5)
        
        frm = ctk.CTkFrame(right); frm.pack(fill="x", padx=10)
        ctk.CTkLabel(frm, text="Tên NCC:").grid(row=0, column=0, sticky="w"); self.en = ctk.CTkEntry(frm, width=200); self.en.grid(row=0, column=1, pady=5)
        ctk.CTkLabel(frm, text="SĐT:").grid(row=1, column=0, sticky="w"); self.ep = ctk.CTkEntry(frm, width=200); self.ep.grid(row=1, column=1, pady=5)
        ctk.CTkLabel(frm, text="Địa chỉ:").grid(row=2, column=0, sticky="w"); self.ea = ctk.CTkEntry(frm, width=200); self.ea.grid(row=2, column=1, pady=5)
        
        btn = ctk.CTkFrame(right); btn.pack(pady=10)
        ctk.CTkButton(btn, text="Thêm", command=self.add, width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Sửa", command=self.upd, width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Xóa", command=self.dele, fg_color="red", width=60).pack(side="left", padx=2)
        ctk.CTkButton(btn, text="Clear", command=self.clear, fg_color="gray", width=60).pack(side="left", padx=2)
        
        self.htree = ttk.Treeview(right, columns=("c","d","t"), show="headings", height=8)
        self.htree.heading("c", text="Mã phiếu"); self.htree.heading("t", text="Tổng tiền")
        self.htree.pack(fill="both", expand=True, padx=5, pady=5)
    def load_data(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for r in self.db.get_suppliers_full(): self.tree.insert("", "end", values=(r[0], r[1], r[2]))
    def on_select(self, e):
        try:
            sid = self.tree.item(self.tree.selection()[0], "values")[0]
            r = next(x for x in self.db.get_suppliers_full() if str(x[0])==str(sid))
            self.sid = r[0]; self.en.delete(0,"end"); self.en.insert(0, r[1])
            self.ep.delete(0,"end"); self.ep.insert(0, r[2]); self.ea.delete(0,"end"); self.ea.insert(0, r[3])
            for i in self.htree.get_children(): self.htree.delete(i)
            for h in self.db.get_supplier_history(self.sid): self.htree.insert("", "end", values=(h[0], h[1], "{:,.0f}".format(h[2])))
        except: pass
    def add(self): self.db.add_supplier(self.en.get(), self.ep.get(), self.ea.get()); self.load_data(); self.clear()
    def upd(self): 
        if hasattr(self,'sid'): self.db.update_supplier(self.sid, self.en.get(), self.ep.get(), self.ea.get()); self.load_data()
    def dele(self): 
        if hasattr(self,'sid') and self.db.delete_supplier(self.sid)[0]: self.load_data(); self.clear()
    def clear(self):
        self.en.delete(0,"end"); self.ep.delete(0,"end"); self.ea.delete(0,"end")
        if hasattr(self,'sid'): del self.sid

class CRMTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db=db; self.setup(); self.load()

    def setup(self):
        self.grid_columnconfigure(0, weight=1); self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # --- DANH SÁCH KHÁCH HÀNG (Bên Trái) ---
        l = ctk.CTkFrame(self); l.grid(row=0, column=0, sticky="nsew", padx=5)
        
        ctk.CTkLabel(l, text="DANH SÁCH KHÁCH HÀNG", font=("Arial", 14, "bold")).pack(pady=5)
        
        search_fr = ctk.CTkFrame(l, fg_color="transparent"); search_fr.pack(fill="x", padx=5)
        self.ent_search = ctk.CTkEntry(search_fr, placeholder_text="Tìm tên hoặc SĐT...")
        self.ent_search.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(search_fr, text="Tìm", width=60, command=self.load).pack(side="left", padx=5)

        self.tr = ttk.Treeview(l, columns=("id","n","p","r"), show="headings")
        self.tr.heading("n", text="Tên"); self.tr.column("n", width=150)
        self.tr.heading("p", text="SĐT"); self.tr.column("p", width=100)
        self.tr.heading("r", text="Hạng"); self.tr.column("r", width=80)
        self.tr.pack(fill="both", expand=True, padx=5, pady=5)
        self.tr.bind("<<TreeviewSelect>>", self.sel)
        
        # --- THÔNG TIN CHI TIẾT (Bên Phải) ---
        r = ctk.CTkFrame(self); r.grid(row=0, column=1, sticky="nsew", padx=5)
        
        ctk.CTkLabel(r, text="THÔNG TIN & LỊCH SỬ MUA", font=("Arial", 14, "bold")).pack(pady=5)

        # Form nhập liệu
        f = ctk.CTkFrame(r); f.pack(fill="x", pady=5)
        ctk.CTkLabel(f, text="Tên KH:").grid(row=0, column=0, sticky="w", padx=5); 
        self.en=ctk.CTkEntry(f, width=250); self.en.grid(row=0, column=1, pady=5)
        
        ctk.CTkLabel(f, text="SĐT:").grid(row=1, column=0, sticky="w", padx=5); 
        self.ep=ctk.CTkEntry(f, width=250); self.ep.grid(row=1, column=1, pady=5)
        
        ctk.CTkLabel(f, text="Email:").grid(row=2, column=0, sticky="w", padx=5); 
        self.ee=ctk.CTkEntry(f, width=250); self.ee.grid(row=2, column=1, pady=5)
        
        # Nút chức năng
        b = ctk.CTkFrame(r); b.pack(pady=5)
        ctk.CTkButton(b, text="Lưu Mới", command=self.add, fg_color="green", width=80).pack(side="left", padx=2)
        ctk.CTkButton(b, text="Cập Nhật", command=self.upd, width=80).pack(side="left", padx=2)
        ctk.CTkButton(b, text="Xóa Form", command=self.clear_form, fg_color="gray", width=80).pack(side="left", padx=2)
        
        # Bảng Lịch sử mua hàng
        ctk.CTkLabel(r, text="Lịch sử đơn hàng (Double click để xem chi tiết)", text_color="gray").pack(pady=(15,0))
        
        self.th = ttk.Treeview(r, columns=("c","d","t"), show="headings")
        self.th.heading("c", text="Mã HĐ"); self.th.column("c", width=100)
        self.th.heading("d", text="Ngày mua"); self.th.column("d", width=150)
        self.th.heading("t", text="Tổng tiền"); self.th.column("t", width=120)
        self.th.pack(fill="both", expand=True, pady=5, padx=5)
        
        # --- QUAN TRỌNG: BIND SỰ KIỆN DOUBLE CLICK ---
        self.th.bind("<Double-1>", self.show_invoice_detail)

    def load(self):
        for i in self.tr.get_children(): self.tr.delete(i)
        keyword = getattr(self, 'ent_search', None).get() if hasattr(self, 'ent_search') else ""
        for x in self.db.get_customers(keyword): 
            self.tr.insert("","end",values=(x[0],x[1],x[2],x[5]))

    def sel(self, e):
        try:
            cid=self.tr.item(self.tr.selection()[0],"values")[0]
            c=next(x for x in self.db.get_customers() if str(x[0])==str(cid))
            self.cid=c[0]; self.en.delete(0,"end"); self.en.insert(0,c[1])
            self.ep.delete(0,"end"); self.ep.insert(0,c[2]); self.ee.delete(0,"end"); self.ee.insert(0,c[3] or "")
            
            # Load lịch sử mua hàng của khách này
            for i in self.th.get_children(): self.th.delete(i)
            for h in self.db.get_customer_history(self.cid): 
                self.th.insert("","end",values=(h[0],h[1],"{:,.0f}".format(h[2])))
        except: pass

    def add(self): 
        if self.db.add_customer(self.en.get(), self.ep.get(), self.ee.get())[0]:
            messagebox.showinfo("OK", "Thêm thành công"); self.load(); self.clear_form()
        else: messagebox.showerror("Lỗi", "Thêm thất bại (SĐT trùng?)")

    def upd(self): 
        if hasattr(self,'cid'): 
            if self.db.update_customer(self.cid, self.en.get(), self.ep.get(), self.ee.get())[0]:
                messagebox.showinfo("OK", "Đã cập nhật"); self.load()

    def clear_form(self):
        self.en.delete(0,"end"); self.ep.delete(0,"end"); self.ee.delete(0,"end")
        if hasattr(self,'cid'): del self.cid
        for i in self.th.get_children(): self.th.delete(i)

    # --- HÀM MỚI: HIỂN THỊ CHI TIẾT HÓA ĐƠN ---
    def show_invoice_detail(self, event):
        try:
            item = self.th.selection()[0]
            values = self.th.item(item, "values")
            code = values[0]
            date_str = values[1]
            total_str = values[2]

            top = ctk.CTkToplevel(self)
            top.geometry("600x450")
            top.title(f"Chi tiết hóa đơn: {code}")
            top.grab_set()

            ctk.CTkLabel(top, text=f"CHI TIẾT ĐƠN HÀNG #{code}", font=("Arial", 16, "bold")).pack(pady=10)
            ctk.CTkLabel(top, text=f"Ngày: {date_str} | Tổng: {total_str} VND").pack(pady=(0,10))

            cols = ("title", "qty", "price", "sum")
            tree = ttk.Treeview(top, columns=cols, show="headings")
            tree.heading("title", text="Tên sách"); tree.column("title", width=250)
            tree.heading("qty", text="SL"); tree.column("qty", width=50, anchor="center")
            tree.heading("price", text="Đơn giá"); tree.column("price", width=100, anchor="e")
            tree.heading("sum", text="Thành tiền"); tree.column("sum", width=120, anchor="e")
            tree.pack(fill="both", expand=True, padx=10, pady=5)

            details = self.db.get_order_details_by_code(code)
            total_calc = 0
            for d in details:
                tree.insert("", "end", values=(d[0], d[1], f"{d[2]:,.0f}", f"{d[3]:,.0f}"))
                total_calc += d[3]
            
            ctk.CTkLabel(top, text=f"Tổng cộng hàng hóa: {total_calc:,.0f} VND", font=("Arial", 12, "bold")).pack(pady=5)

            # --- CHỨC NĂNG XUẤT CSV ---
            def export_this_invoice():
                path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    initialfile=f"Invoice_{code}.csv",
                    filetypes=[("CSV", "*.csv")]
                )
                if path:
                    try:
                        with open(path, "w", newline="", encoding="utf-8-sig") as f:
                            writer = csv.writer(f)
                            # Header tùy chỉnh cho hóa đơn
                            writer.writerow(["Mã HĐ", code, "Ngày", date_str])
                            writer.writerow(["Tên Sách", "Số Lượng", "Đơn Giá", "Thành Tiền"]) # Tiêu đề cột
                            
                            for d in details:
                                writer.writerow([d[0], d[1], d[2], d[3]])
                                
                            writer.writerow([])
                            writer.writerow(["", "", "TỔNG CỘNG", total_calc])
                            
                        messagebox.showinfo("OK", "Đã xuất hóa đơn ra file CSV")
                        top.lift()
                    except Exception as e:
                        messagebox.showerror("Lỗi", str(e))

            # Khu vực nút bấm
            btn_box = ctk.CTkFrame(top, fg_color="transparent")
            btn_box.pack(pady=10)
            ctk.CTkButton(btn_box, text="Xuất CSV", command=export_this_invoice).pack(side="left", padx=5)
            ctk.CTkButton(btn_box, text="Đóng", command=top.destroy, fg_color="gray").pack(side="left", padx=5)

        except IndexError: pass
        except Exception as e: messagebox.showerror("Lỗi", f"Chi tiết: {e}")

class UserTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db=db; self.setup(); self.load()
    def setup(self):
        l=ctk.CTkFrame(self); l.pack(side="left", fill="y", padx=5, pady=5)
        ctk.CTkLabel(l, text="QUẢN LÝ NHÂN VIÊN", font=("Arial", 14, "bold")).pack(pady=10)
        ctk.CTkLabel(l, text="User:").pack(anchor="w"); self.eu=ctk.CTkEntry(l); self.eu.pack(pady=5)
        ctk.CTkLabel(l, text="Pass:").pack(anchor="w"); self.ep=ctk.CTkEntry(l, show="*"); self.ep.pack(pady=5)
        ctk.CTkLabel(l, text="Name:").pack(anchor="w"); self.en=ctk.CTkEntry(l); self.en.pack(pady=5)
        ctk.CTkLabel(l, text="Role:").pack(anchor="w"); self.er=ctk.CTkComboBox(l, values=["admin","warehouse","cashier"]); self.er.pack(pady=5)
        ctk.CTkButton(l, text="Tạo mới", command=self.add, fg_color="green").pack(pady=15, fill="x")
        ctk.CTkButton(l, text="Xóa", command=self.dele, fg_color="red").pack(fill="x")
        
        r=ctk.CTkFrame(self); r.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        self.tr=ttk.Treeview(r, columns=("id","u","n","r"), show="headings")
        for c,t in zip(["id","u","n","r"],["ID","User","Tên","Quyền"]): self.tr.heading(c, text=t)
        self.tr.pack(fill="both", expand=True)
    def load(self): self.tr.delete(*self.tr.get_children()); [self.tr.insert("","end",values=x) for x in self.db.get_users()]
    def add(self): self.db.add_user(self.eu.get(), self.ep.get(), self.en.get(), self.er.get()); self.load()
    def dele(self):
        try: self.db.delete_user(self.tr.item(self.tr.selection()[0],"values")[0]); self.load()
        except: pass

class ReportTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent); self.db=db; self.setup()

    def setup(self):
        c = ctk.CTkFrame(self); c.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(c, text="Loại báo cáo:").pack(side="left", padx=5)
        self.cb = ctk.CTkComboBox(c, values=["Doanh thu theo ngày", "Top sách bán chạy", "Sách sắp hết hàng (Low Stock)"], width=250)
        self.cb.pack(side="left", padx=5); self.cb.set("Doanh thu theo ngày")
        
        ctk.CTkButton(c, text="Xem Báo Cáo", command=self.load).pack(side="left", padx=5)
        ctk.CTkButton(c, text="Xuất CSV", command=self.exp).pack(side="right", padx=5)
        
        ctk.CTkLabel(self, text="💡 Gợi ý: Nhấn đúp chuột vào dòng để xem chi tiết", text_color="gray").pack(pady=(0,5))

        self.tr = ttk.Treeview(self, show="headings")
        self.tr.pack(fill="both", expand=True, padx=10, pady=5)
        
        # BIND SỰ KIỆN DOUBLE CLICK
        self.tr.bind("<Double-1>", self.on_double_click)

    def load(self):
        t = self.cb.get(); self.tr.delete(*self.tr.get_children()); self.tr["columns"]=[]
        
        if t == "Doanh thu theo ngày":
            self.tr["columns"]=("d","c","t")
            self.tr.heading("d",text="Ngày"); self.tr.column("d", width=150)
            self.tr.heading("c",text="Số đơn"); self.tr.column("c", width=100)
            self.tr.heading("t",text="Doanh thu"); self.tr.column("t", width=150)
            for r in self.db.get_revenue_stats(): 
                self.tr.insert("","end",values=(r[0],r[1],"{:,.0f}".format(r[2])))
                
        elif t == "Top sách bán chạy":
            self.tr["columns"]=("n","q","t")
            self.tr.heading("n",text="Sách"); self.tr.column("n", width=300)
            self.tr.heading("q",text="SL Bán"); self.tr.column("q", width=100)
            self.tr.heading("t",text="Doanh số"); self.tr.column("t", width=150)
            for r in self.db.get_best_sellers(): 
                self.tr.insert("","end",values=(r[0],r[1],"{:,.0f}".format(r[2])))
                
        else: # Low stock
            self.tr["columns"]=("s","n","q")
            self.tr.heading("s",text="SKU"); self.tr.column("s", width=80)
            self.tr.heading("n",text="Tên"); self.tr.column("n", width=300)
            self.tr.heading("q",text="Tồn"); self.tr.column("q", width=80)
            for r in self.db.get_low_stock(): 
                self.tr.insert("","end",values=r)

    def exp(self):
        p = filedialog.asksaveasfilename(defaultextension=".csv")
        if p:
            try:
                with open(p,"w",newline="",encoding="utf-8-sig") as f:
                    w=csv.writer(f); w.writerow([self.tr.heading(c)["text"] for c in self.tr["columns"]])
                    for i in self.tr.get_children(): w.writerow(self.tr.item(i)["values"])
                messagebox.showinfo("OK","Đã xuất file thành công")
            except Exception as e: messagebox.showerror("Lỗi", str(e))

    # --- HÀM XỬ LÝ DOUBLE CLICK ---
    def on_double_click(self, event):
        try:
            item = self.tr.selection()[0]
            values = self.tr.item(item, "values")
            report_type = self.cb.get()

            # Tạo cửa sổ Popup
            top = ctk.CTkToplevel(self)
            top.geometry("700x450")
            top.grab_set()

            # --- HÀM HỖ TRỢ XUẤT CSV CHO POPUP ---
            def save_popup_csv(tree_widget, filename_prefix):
                path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    initialfile=f"{filename_prefix}_{int(time.time())}.csv",
                    filetypes=[("CSV", "*.csv")]
                )
                if path:
                    try:
                        with open(path, "w", newline="", encoding="utf-8-sig") as f:
                            writer = csv.writer(f)
                            # Lấy tiêu đề cột
                            cols = tree_widget["columns"]
                            headers = [tree_widget.heading(c)["text"] for c in cols]
                            writer.writerow(headers)
                            # Lấy dữ liệu dòng
                            for child in tree_widget.get_children():
                                writer.writerow(tree_widget.item(child)["values"])
                        messagebox.showinfo("Thành công", "Đã xuất file CSV!")
                        top.lift() # Đưa cửa sổ lên trên lại sau khi xong
                    except Exception as e:
                        messagebox.showerror("Lỗi", str(e))

            if report_type == "Doanh thu theo ngày":
                date_str = values[0]
                top.title(f"Chi tiết ngày: {date_str}")
                ctk.CTkLabel(top, text=f"ĐƠN HÀNG NGÀY {date_str}", font=("Arial", 14, "bold")).pack(pady=10)
                
                cols = ("code", "name", "total", "disc", "final", "time")
                tree = ttk.Treeview(top, columns=cols, show="headings")
                tree.heading("code", text="Mã HĐ"); tree.column("code", width=80)
                tree.heading("name", text="Khách hàng"); tree.column("name", width=150)
                tree.heading("total", text="Tổng tiền"); tree.column("total", width=100)
                tree.heading("disc", text="Giảm"); tree.column("disc", width=80)
                tree.heading("final", text="Thực thu"); tree.column("final", width=100)
                tree.heading("time", text="Giờ tạo"); tree.column("time", width=120)
                tree.pack(fill="both", expand=True, padx=10, pady=5)
                
                orders = self.db.get_orders_by_date(date_str)
                for o in orders:
                    time_only = str(o[5]).split(" ")[1] if " " in str(o[5]) else str(o[5])
                    tree.insert("", "end", values=(o[0], o[1], f"{o[2]:,.0f}", f"{o[3]:,.0f}", f"{o[4]:,.0f}", time_only))
                
                # Nút xuất CSV
                ctk.CTkButton(top, text="Xuất CSV Chi Tiết", command=lambda: save_popup_csv(tree, f"Revenue_{date_str}")).pack(pady=10)

            elif report_type == "Top sách bán chạy":
                book_title = values[0]
                top.title(f"Lịch sử bán: {book_title}")
                ctk.CTkLabel(top, text=f"LỊCH SỬ BÁN: {book_title}", font=("Arial", 14, "bold")).pack(pady=10)
                
                cols = ("date", "code", "cust", "qty", "price")
                tree = ttk.Treeview(top, columns=cols, show="headings")
                tree.heading("date", text="Ngày"); tree.column("date", width=150)
                tree.heading("code", text="Mã HĐ"); tree.column("code", width=100)
                tree.heading("cust", text="Khách hàng"); tree.column("cust", width=150)
                tree.heading("qty", text="SL"); tree.column("qty", width=60)
                tree.heading("price", text="Giá bán"); tree.column("price", width=100)
                tree.pack(fill="both", expand=True, padx=10, pady=5)
                
                history = self.db.get_book_sales_history(book_title)
                for h in history:
                    tree.insert("", "end", values=(h[0], h[1], h[2], h[3], f"{h[4]:,.0f}"))
                
                # Nút xuất CSV
                ctk.CTkButton(top, text="Xuất CSV Chi Tiết", command=lambda: save_popup_csv(tree, "Book_History")).pack(pady=10)

            elif report_type == "Sách sắp hết hàng (Low Stock)":
                # Với loại này, chỉ cần hiện thông báo đơn giản hoặc hướng dẫn nhập hàng
                sku = values[0]; name = values[1]; stock = values[2]
                top.geometry("400x200")
                top.title("Cảnh báo nhập hàng")
                ctk.CTkLabel(top, text="⚠️ CẢNH BÁO TỒN KHO THẤP", font=("Arial", 16, "bold"), text_color="orange").pack(pady=20)
                ctk.CTkLabel(top, text=f"Sách: {name}\nSKU: {sku}").pack()
                ctk.CTkLabel(top, text=f"Hiện chỉ còn: {stock} quyển", font=("Arial", 14, "bold")).pack(pady=10)
                ctk.CTkLabel(top, text="Vui lòng qua tab 'Nhập Hàng' để bổ sung kho.").pack(pady=10)

        except Exception as e:
            # Bỏ qua lỗi nếu click vào dòng trống
            print(f"Lỗi double click: {e}")
    def load(self):
        t = self.cb.get(); self.tr.delete(*self.tr.get_children()); self.tr["columns"]=[]
        if t == "Doanh thu theo ngày":
            self.tr["columns"]=("d","c","t"); self.tr.heading("d",text="Ngày"); self.tr.heading("c",text="Số đơn"); self.tr.heading("t",text="Doanh thu")
            for r in self.db.get_revenue_stats(): self.tr.insert("","end",values=(r[0],r[1],"{:,.0f}".format(r[2])))
        elif t == "Top sách bán chạy":
            self.tr["columns"]=("n","q","t"); self.tr.heading("n",text="Sách"); self.tr.heading("q",text="SL Bán"); self.tr.heading("t",text="Doanh số")
            for r in self.db.get_best_sellers(): self.tr.insert("","end",values=(r[0],r[1],"{:,.0f}".format(r[2])))
        else:
            self.tr["columns"]=("s","n","q"); self.tr.heading("s",text="SKU"); self.tr.heading("n",text="Tên"); self.tr.heading("q",text="Tồn")
            for r in self.db.get_low_stock(): self.tr.insert("","end",values=r)
    def exp(self):
        p = filedialog.asksaveasfilename(defaultextension=".csv")
        if p:
            with open(p,"w",newline="",encoding="utf-8-sig") as f:
                w=csv.writer(f); w.writerow([self.tr.heading(c)["text"] for c in self.tr["columns"]])
                for i in self.tr.get_children(): w.writerow(self.tr.item(i)["values"])
            messagebox.showinfo("OK","Đã xuất")

# =================================================================================
# MAIN APP - CẤU TRÚC SIDEBAR HIỆN ĐẠI
# =================================================================================
class LoginWindow(ctk.CTkToplevel):
    def __init__(self, parent, db, on_success):
        super().__init__(parent); self.db=db; self.on_success=on_success
        self.title("Login"); self.geometry("320x240"); self.resizable(False, False)
        
        # Căn giữa màn hình
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 320) // 2
        y = (self.winfo_screenheight() - 240) // 2
        self.geometry(f"+{x}+{y}")
        
        ctk.CTkLabel(self, text="ĐĂNG NHẬP HỆ THỐNG", font=("Arial", 16, "bold")).pack(pady=20)
        self.eu=ctk.CTkEntry(self, placeholder_text="Username", width=220); self.eu.pack(pady=5)
        self.ep=ctk.CTkEntry(self, placeholder_text="Password", show="*", width=220); self.ep.pack(pady=5)
        self.ep.bind("<Return>", self.login)
        ctk.CTkButton(self, text="Đăng nhập", command=self.login, width=220).pack(pady=20)
        self.protocol("WM_DELETE_WINDOW", parent.destroy)
        
    def login(self, e=None):
        u = self.db.login(self.eu.get(), self.ep.get())
        if u: self.on_success(u); self.destroy()
        else: messagebox.showerror("Lỗi", "Sai tài khoản hoặc mật khẩu")

class BookstoreApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("BOOKSTORE PRO MANAGER"); self.geometry("1280x800")
        self.withdraw(); self.db = DBManager()
        self.current_user = None; self.frames = {}
        setup_treeview_style() # Áp dụng style bảng đẹp
        LoginWindow(self, self.db, self.on_login)
        
    def on_login(self, user):
        self.current_user = user; self.deiconify()
        self.setup_main_ui()
        
    def setup_main_ui(self):
        # Sidebar
        sb = ctk.CTkFrame(self, width=220, corner_radius=0); sb.pack(side="left", fill="y")
        ctk.CTkLabel(sb, text="BOOKSTORE\nPRO", font=("Arial", 22, "bold")).pack(pady=30)
        ctk.CTkLabel(sb, text=f"👤 {self.current_user[3]}\n({self.current_user[4]})", text_color="gray").pack(pady=(0,20))
        
        # Main Area
        self.main = ctk.CTkFrame(self, corner_radius=0, fg_color="#1a1a1a"); self.main.pack(side="right", fill="both", expand=True)
        
        role = self.current_user[4]
        btns = []
        if role in ['admin', 'warehouse']:
            self.frames["BookTab"] = BookTab(self.main, self.db)
            self.frames["SupplierTab"] = SupplierTab(self.main, self.db)
            self.frames["WarehouseTab"] = WarehouseTab(self.main, self.db)
            btns.extend([("📖 Sách", "BookTab"), ("🏭 Nhà Cung Cấp", "SupplierTab"), ("📦 Kho Hàng", "WarehouseTab")])
            
        if role in ['admin', 'cashier']:
            self.frames["POSTab"] = POSTab(self.main, self.db)
            self.frames["CRMTab"] = CRMTab(self.main, self.db)
            btns.extend([("🛒 Bán Hàng (POS)", "POSTab"), ("👥 Khách Hàng", "CRMTab")])
            
        if role == 'admin':
            self.frames["UserTab"] = UserTab(self.main, self.db)
            self.frames["ReportTab"] = ReportTab(self.main, self.db)
            btns.extend([("🔑 Nhân Sự", "UserTab"), ("📊 Báo Cáo", "ReportTab")])
            
        for txt, key in btns:
            ctk.CTkButton(sb, text=txt, command=lambda k=key: self.show(k), fg_color="transparent", anchor="w", height=40, font=("Arial", 13)).pack(fill="x", padx=10, pady=2)
            
        ctk.CTkButton(sb, text="🚪 Đăng xuất", command=self.destroy, fg_color="#cf3434", height=40).pack(side="bottom", fill="x", padx=20, pady=20)
        
        self.show(btns[0][1])

    def show(self, name):
        for f in self.frames.values(): f.pack_forget()
        fr = self.frames[name]; fr.pack(fill="both", expand=True)
        if hasattr(fr, 'refresh_data'): fr.refresh_data()
        elif hasattr(fr, 'load_data'): fr.load_data()
        elif hasattr(fr, 'load_books'): fr.load_books()

if __name__ == "__main__":
    app = BookstoreApp()
    app.mainloop()