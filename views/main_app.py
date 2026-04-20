import customtkinter as ctk

from database.db_manager import DBManager
from utils.style_helpers import setup_treeview_style
from views.login_window import LoginWindow

# Placeholder imports that will be filled next
from views.book_tab import BookTab
from views.warehouse_tab import WarehouseTab
from views.pos_tab import POSTab
from views.supplier_tab import SupplierTab
from views.crm_tab import CRMTab
from views.user_tab import UserTab
from views.report_tab import ReportTab

class BookstoreApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("BOOKSTORE PRO MANAGER")
        self.geometry("1280x800")
        self.withdraw()
        self.db = DBManager()
        self.current_user = None
        self.frames = {}
        setup_treeview_style() # Áp dụng style bảng đẹp
        LoginWindow(self, self.db, self.on_login)
        
    def on_login(self, user):
        self.current_user = user
        self.deiconify()
        self.setup_main_ui()
        
    def setup_main_ui(self):
        # Sidebar
        sb = ctk.CTkFrame(self, width=220, corner_radius=0)
        sb.pack(side="left", fill="y")
        ctk.CTkLabel(sb, text="BOOKSTORE\nPRO", font=("Arial", 22, "bold")).pack(pady=30)
        ctk.CTkLabel(sb, text=f"👤 {self.current_user[3]}\n({self.current_user[4]})", text_color="gray").pack(pady=(0,20))
        
        # Main Area
        self.main = ctk.CTkFrame(self, corner_radius=0, fg_color="#1a1a1a")
        self.main.pack(side="right", fill="both", expand=True)
        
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
        
        if btns:
            self.show(btns[0][1])

    def show(self, name):
        for f in self.frames.values(): 
            f.pack_forget()
        fr = self.frames[name]
        fr.pack(fill="both", expand=True)
        if hasattr(fr, 'refresh_data'): fr.refresh_data()
        elif hasattr(fr, 'load_data'): fr.load_data()
        elif hasattr(fr, 'load_books'): fr.load_books()
