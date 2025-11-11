import tkinter as tk
from app import ReportExtractorApp
from tkinter import messagebox
import sys

# (ตรวจสอบไลบรารี)
try:
    import pandas
    import pypdf
    import docx
    import openpyxl
    import pypandoc
    import pytest
    if sys.platform == "win32":
        import win32com.client
except ImportError as e:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("ขาดไลบรารี",
                         f"ขาดไลบรารีที่จำเป็น: {e}\n\n"
                         "กรุณาติดตั้งด้วยคำสั่งใน requirements.txt")
    sys.exit()

# (จัดการ PyPandoc บน Windows)
try:
    if sys.platform == "win32":
        import pypandoc.pandoc_download
        pypandoc.pandoc_download.download_pandoc()
except Exception as e:
    print(f"Warning: Could not download pandoc: {e}")

# (ส่วนเริ่มโปรแกรม)
if __name__ == "__main__":
    root = tk.Tk()
    app = ReportExtractorApp(root)
    root.mainloop()