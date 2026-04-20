import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
import csv

class CRMTab(ctk.CTkFrame):
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db=db
        self.setup()
        self.load()

    def setup(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        l = ctk.CTkFrame(self)
        l.grid(row=0, column=0, sticky="nsew", padx=5)
        
        ctk.CTkLabel(l, text="DANH SÁCH KHÁCH HÀNG", font=("Arial", 14, "bold")).pack(pady=5)
        
        search_fr = ctk.CTkFrame(l, fg_color="transparent")
        search_fr.pack(fill="x", padx=5)
        self.ent_search = ctk.CTkEntry(search_fr, placeholder_text="Tìm tên hoặc SĐT...")
        self.ent_search.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(search_fr, text="Tìm", width=60, command=self.load).pack(side="left", padx=5)

        self.tr = ttk.Treeview(l, columns=("id","n","p","r"), show="headings")
        self.tr.heading("n", text="Tên"); self.tr.column("n", width=150)
        self.tr.heading("p", text="SĐT"); self.tr.column("p", width=100)
        self.tr.heading("r", text="Hạng"); self.tr.column("r", width=80)
        self.tr.pack(fill="both", expand=True, padx=5, pady=5)
        self.tr.bind("<<TreeviewSelect>>", self.sel)
        
        r = ctk.CTkFrame(self)
        r.grid(row=0, column=1, sticky="nsew", padx=5)
        
        ctk.CTkLabel(r, text="THÔNG TIN & LỊCH SỬ MUA", font=("Arial", 14, "bold")).pack(pady=5)

        f = ctk.CTkFrame(r)
        f.pack(fill="x", pady=5)
        ctk.CTkLabel(f, text="Tên KH:").grid(row=0, column=0, sticky="w", padx=5) 
        self.en=ctk.CTkEntry(f, width=250); self.en.grid(row=0, column=1, pady=5)
        
        ctk.CTkLabel(f, text="SĐT:").grid(row=1, column=0, sticky="w", padx=5)
        self.ep=ctk.CTkEntry(f, width=250); self.ep.grid(row=1, column=1, pady=5)
        
        ctk.CTkLabel(f, text="Email:").grid(row=2, column=0, sticky="w", padx=5)
        self.ee=ctk.CTkEntry(f, width=250); self.ee.grid(row=2, column=1, pady=5)
        
        b = ctk.CTkFrame(r)
        b.pack(pady=5)
        ctk.CTkButton(b, text="Lưu Mới", command=self.add, fg_color="green", width=80).pack(side="left", padx=2)
        ctk.CTkButton(b, text="Cập Nhật", command=self.upd, width=80).pack(side="left", padx=2)
        ctk.CTkButton(b, text="Xóa Form", command=self.clear_form, fg_color="gray", width=80).pack(side="left", padx=2)
        
        ctk.CTkLabel(r, text="Lịch sử đơn hàng (Double click để xem chi tiết)", text_color="gray").pack(pady=(15,0))
        
        self.th = ttk.Treeview(r, columns=("c","d","t"), show="headings")
        self.th.heading("c", text="Mã HĐ"); self.th.column("c", width=100)
        self.th.heading("d", text="Ngày mua"); self.th.column("d", width=150)
        self.th.heading("t", text="Tổng tiền"); self.th.column("t", width=120)
        self.th.pack(fill="both", expand=True, pady=5, padx=5)
        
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
            self.cid=c[0]
            self.en.delete(0,"end"); self.en.insert(0,c[1])
            self.ep.delete(0,"end"); self.ep.insert(0,c[2])
            self.ee.delete(0,"end"); self.ee.insert(0,c[3] or "")
            
            for i in self.th.get_children(): self.th.delete(i)
            for h in self.db.get_customer_history(self.cid): 
                self.th.insert("","end",values=(h[0],h[1],"{:,.0f}".format(h[2])))
        except: 
            pass

    def add(self): 
        if self.db.add_customer(self.en.get(), self.ep.get(), self.ee.get())[0]:
            messagebox.showinfo("OK", "Thêm thành công")
            self.load()
            self.clear_form()
        else: 
            messagebox.showerror("Lỗi", "Thêm thất bại (SĐT trùng?)")

    def upd(self): 
        if hasattr(self,'cid'): 
            if self.db.update_customer(self.cid, self.en.get(), self.ep.get(), self.ee.get())[0]:
                messagebox.showinfo("OK", "Đã cập nhật")
                self.load()

    def clear_form(self):
        self.en.delete(0,"end"); self.ep.delete(0,"end"); self.ee.delete(0,"end")
        if hasattr(self,'cid'): del self.cid
        for i in self.th.get_children(): self.th.delete(i)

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
                            writer.writerow(["Mã HĐ", code, "Ngày", date_str])
                            writer.writerow(["Tên Sách", "Số Lượng", "Đơn Giá", "Thành Tiền"]) 
                            
                            for d in details:
                                writer.writerow([d[0], d[1], d[2], d[3]])
                                
                            writer.writerow([])
                            writer.writerow(["", "", "TỔNG CỘNG", total_calc])
                            
                        messagebox.showinfo("OK", "Đã xuất hóa đơn ra file CSV")
                        top.lift()
                    except Exception as e:
                        messagebox.showerror("Lỗi", str(e))

            btn_box = ctk.CTkFrame(top, fg_color="transparent")
            btn_box.pack(pady=10)
            ctk.CTkButton(btn_box, text="Xuất CSV", command=export_this_invoice).pack(side="left", padx=5)
            ctk.CTkButton(btn_box, text="Đóng", command=top.destroy, fg_color="gray").pack(side="left", padx=5)

        except IndexError: 
            pass
        except Exception as e: 
            messagebox.showerror("Lỗi", f"Chi tiết: {e}")
