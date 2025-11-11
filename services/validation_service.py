import tkinter as tk
from tkinter import Toplevel, Label, Entry, Button, Checkbutton, BooleanVar
from config import CRITICAL_FIELDS, VALIDATION_RULES

class CustomValidationDialog:
    def __init__(self, parent, title, prompt):
        self.parent = parent
        self.result = None
        self.skip_all = False
        self.dialog = Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("450x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        Label(self.dialog, text=prompt, wraplength=400, justify="left").pack(pady=10, padx=10)
        self.entry = Entry(self.dialog, width=60)
        self.entry.pack(pady=5, padx=10, fill="x")
        self.entry.focus_set()
        self.skip_all_var = BooleanVar()
        self.skip_all_check = Checkbutton(self.dialog, text="ไม่ต้องถามอีก (ข้ามทั้งหมด)", variable=self.skip_all_var)
        self.skip_all_check.pack(pady=5)
        ok_btn = Button(self.dialog, text="ตกลง (OK)", command=self.on_ok, default="active")
        ok_btn.pack(pady=10)
        self.dialog.bind("<Return>", lambda event: self.on_ok())
        self.dialog.bind("<Escape>", lambda event: self.dialog.destroy())
    def on_ok(self):
        self.result = self.entry.get().strip()
        self.skip_all = self.skip_all_var.get()
        self.dialog.destroy()
    def show(self):
        self.parent.wait_window(self.dialog)
        return self.result, self.skip_all

def _is_value_suspicious(field, value):
    if not value: return True
    if field in VALIDATION_RULES and len(str(value)) < VALIDATION_RULES[field]:
        return True
    return False

def validate_and_prompt(root_window, summary_data, file_name, log_callback):
    cleaned_data = summary_data.copy()
    log_callback("\n--- 🔍 กำลังตรวจสอบข้อมูล (Validation Layer) ---")
    new_skip_all_state = False
    found_suspicious = False
        
    for field in CRITICAL_FIELDS:
        value = cleaned_data.get(field)
        if _is_value_suspicious(field, value):
            found_suspicious = True
            log_callback(f"\n⚠️  ไฟล์: {file_name}")
            log_callback(f"❌  ข้อมูลสำคัญ '{field}' น่าสงสัย!")
            log_callback(f"    (ค่าที่อ่านได้: {value})")
            prompt = f"ไม่พบข้อมูล '{field}' (ค่าที่อ่านได้: {value})\nกรุณาป้อนข้อมูล (หรือกด OK เพื่อข้าม):"
            dialog = CustomValidationDialog(root_window, f"ต้องการข้อมูล (ไฟล์: {file_name})", prompt)
            user_input, skip_all = dialog.show()
            if skip_all:
                new_skip_all_state = True
            if user_input:
                cleaned_data[field] = user_input
                log_callback(f"    👉 ผู้ใช้ป้อน: {user_input}")
            else:
                cleaned_data[field] = f"SKIPPED (Original: {value})"
                log_callback("    👉 ผู้ใช้ข้ามไป")
            if new_skip_all_state:
                log_callback("\n*** ผู้ใช้เลือก 'ข้ามทั้งหมด' --- จะไม่ถามอีก ***")
                break
                
    if not new_skip_all_state and not found_suspicious:
        log_callback("✅ ข้อมูลสรุป (Sheet 1) ครบถ้วน")
            
    return cleaned_data, new_skip_all_state