import os
import customtkinter as ctk

def load_env(filepath=".env"):
    if not os.path.exists(filepath):
        return
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()

def setup_theme():
    # --- CẤU HÌNH GIAO DIỆN CHUNG ---
    ctk.set_appearance_mode("Dark")  # Giao diện tối hiện đại
    ctk.set_default_color_theme("blue")  # Màu chủ đạo xanh dương
