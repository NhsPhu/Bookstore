from config.settings import load_env, setup_theme
from views.main_app import BookstoreApp

if __name__ == "__main__":
    load_env()
    setup_theme()
    app = BookstoreApp()
    app.mainloop()
