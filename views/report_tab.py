import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import csv
import time

class ReportTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db=db
        self.setup()

    def setup(self):
        c = ctk.CTkFrame(self)
        c.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(c, text="Loại báo cáo:").pack(side="left", padx=5)
        self.cb = ctk.CTkComboBox(c, values=["Doanh thu theo ngày", "Top sách bán chạy", "Sách sắp hết hàng (Low Stock)"], width=250)
        self.cb.pack(side="left", padx=5)
        self.cb.set("Doanh thu theo ngày")
        
        ctk.CTkButton(c, text="Xem Báo Cáo", command=self.load).pack(side="left", padx=5)
        ctk.CTkButton(c, text="Xuất CSV", command=self.exp).pack(side="right", padx=5)
        
        ctk.CTkLabel(self, text="💡 Gợi ý: Nhấn đúp chuột vào dòng để xem chi tiết", text_color="gray").pack(pady=(0,5))

        self.tr = ttk.Treeview(self, show="headings")
        self.tr.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.tr.bind("<Double-1>", self.on_double_click)

    def load(self):
        t = self.cb.get()
        self.tr.delete(*self.tr.get_children())
        self.tr["columns"]=[]
        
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
                    w=csv.writer(f)
                    w.writerow([self.tr.heading(c)["text"] for c in self.tr["columns"]])
                    for i in self.tr.get_children(): 
                        w.writerow(self.tr.item(i)["values"])
                messagebox.showinfo("OK","Đã xuất file thành công")
            except Exception as e: 
                messagebox.showerror("Lỗi", str(e))

    def on_double_click(self, event):
        try:
            item = self.tr.selection()[0]
            values = self.tr.item(item, "values")
            report_type = self.cb.get()

            top = ctk.CTkToplevel(self)
            top.geometry("700x450")
            top.grab_set()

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
                            cols = tree_widget["columns"]
                            headers = [tree_widget.heading(c)["text"] for c in cols]
                            writer.writerow(headers)
                            for child in tree_widget.get_children():
                                writer.writerow(tree_widget.item(child)["values"])
                        messagebox.showinfo("Thành công", "Đã xuất file CSV!")
                        top.lift() 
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
                
                ctk.CTkButton(top, text="Xuất CSV Chi Tiết", command=lambda: save_popup_csv(tree, "Book_History")).pack(pady=10)

            elif report_type == "Sách sắp hết hàng (Low Stock)":
                sku = values[0]; name = values[1]; stock = values[2]
                top.geometry("400x200")
                top.title("Cảnh báo nhập hàng")
                ctk.CTkLabel(top, text="⚠️ CẢNH BÁO TỒN KHO THẤP", font=("Arial", 16, "bold"), text_color="orange").pack(pady=20)
                ctk.CTkLabel(top, text=f"Sách: {name}\nSKU: {sku}").pack()
                ctk.CTkLabel(top, text=f"Hiện chỉ còn: {stock} quyển", font=("Arial", 14, "bold")).pack(pady=10)
                ctk.CTkLabel(top, text="Vui lòng qua tab 'Nhập Hàng' để bổ sung kho.").pack(pady=10)

        except Exception as e:
            pass
