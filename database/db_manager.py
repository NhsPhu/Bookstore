import mysql.connector
from tkinter import messagebox
import os
import time
import hashlib

class DBManager:
    def __init__(self, db_name="bookstore_pro"): 
        self.db_config = {
            'host': os.environ.get('DB_HOST', 'localhost'),
            'user': os.environ.get('DB_USER', 'root'), 
            'password': os.environ.get('DB_PASS', ''),
            'database': os.environ.get('DB_NAME', db_name)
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
    
    def get_order_details_by_code(self, code):
        query = """
            SELECT b.title, od.quantity, od.price, od.total 
            FROM order_details od
            JOIN orders o ON od.order_id = o.id
            JOIN books b ON od.book_id = b.id
            WHERE o.code = %s
        """
        self.cur.execute(query, (str(code),))
        return self.cur.fetchall()
