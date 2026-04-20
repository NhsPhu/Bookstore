from tkinter import ttk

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
