import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import pandas as pd
import re

from config import *
from services import file_reader_service, excel_service, validation_service
from parsing import data_parser

class ReportExtractorApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"โปรแกรมกรองรายงาน V2 ({OUTPUT_EXCEL_FILE})")
        self.root.geometry("700x550")
        self.root.minsize(600, 400)
        self.skip_all_validation = False
        
        path_frame = tk.Frame(root, pady=10)
        path_frame.pack(fill='x')
        tk.Label(path_frame, text="เลือกโฟลเดอร์รายงาน:", padx=10).pack(side=tk.LEFT)
        self.folder_path_var = tk.StringVar(value=DEFAULT_FOLDER_PATH)
        self.path_entry = tk.Entry(path_frame, textvariable=self.folder_path_var, width=60)
        self.path_entry.pack(side=tk.LEFT, fill='x', expand=True, padx=5)
        self.browse_btn = tk.Button(path_frame, text="เลือก...", command=self.browse_folder)
        self.browse_btn.pack(side=tk.RIGHT, padx=10)
        
        options_frame = tk.Frame(root, pady=5)
        options_frame.pack(fill='x', padx=10)
        self.process_pdf_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="ประมวลผลไฟล์ .pdf", variable=self.process_pdf_var).pack(side=tk.LEFT)
        self.process_docx_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="ประมวลผลไฟล์ .docx/.doc", variable=self.process_docx_var).pack(side=tk.LEFT, padx=20)
        
        self.start_btn = tk.Button(root, text="เริ่มการถอดข้อมูล", font=("Arial", 12, "bold"), bg="#4CAF50", fg="white", command=self.start_processing)
        self.start_btn.pack(pady=10, fill='x', padx=10)
        
        tk.Label(root, text="หน้าต่าง Log การทำงาน:").pack(anchor='w', padx=10)
        self.log_widget = scrolledtext.ScrolledText(root, height=20, wrap=tk.WORD, state=tk.DISABLED)
        self.log_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path_var.set(folder_selected)

    def log(self, message):
        self.log_widget.config(state=tk.NORMAL)
        self.log_widget.insert(tk.END, message + "\n")
        self.log_widget.config(state=tk.DISABLED)
        self.log_widget.see(tk.END)
        self.root.update_idletasks()

    def get_parsed_filename(self, file_name):
        try:
            match = re.search(r'(\d{2})-(\d+)', file_name)
            if match:
                return match.group(1) + match.group(2).zfill(4)
        except Exception:
            pass
        return f"UNMATCHED_NAME ({file_name[:15]})"

    def start_processing(self):
        folder_path = self.folder_path_var.get()
        if not os.path.exists(folder_path):
            messagebox.showerror("เกิดข้อผิดพลาด", f"ไม่พบโฟลเดอร์: {folder_path}")
            return
        
        self.skip_all_validation = False
        self.start_btn.config(text="กำลังประมวลผล...", state=tk.DISABLED)
        self.log_widget.config(state=tk.NORMAL)
        self.log_widget.delete('1.0', tk.END)
        self.log_widget.config(state=tk.DISABLED)
        
        self.log(f"📂 เริ่มการประมวลผลโฟลเดอร์: {folder_path}")
        
        process_pdf = self.process_pdf_var.get()
        process_docx = self.process_docx_var.get()
        
        all_reports_data = []
        stats = {"pdf": 0, "docx": 0, "unreadable": [], "skipped": set(), "processed": 0}

        try:
            file_list = sorted(os.listdir(folder_path))
        except Exception as e:
            messagebox.showerror("เกิดข้อผิดพลาด", f"ไม่สามารถอ่านไฟล์ในโฟลเดอร์: {e}")
            self.start_btn.config(text="เริ่มการถอดข้อมูล", state=tk.NORMAL)
            return

        for file_name in file_list:
            full_path = os.path.join(folder_path, file_name)
            content = None
            
            if file_name.endswith(".pdf") and process_pdf:
                stats["pdf"] += 1
                self.log(f"\n--- 🚀 กำลังอ่าน PDF: {file_name} ---")
                content = file_reader_service.extract_text_from_pdf(full_path)
            elif file_name.endswith((".docx", ".doc")) and process_docx:
                stats["docx"] += 1
                self.log(f"\n--- 🚀 กำลังอ่าน DOCX/DOC: {file_name} ---")
                content = file_reader_service.read_word_file(full_path)
            else:
                continue

            if not content:
                self.log("⚠️  ข้อผิดพลาด: ไม่พบข้อความในไฟล์นี้")
                stats["unreadable"].append(file_name)
                continue
                
            stats["processed"] += 1
            
            report_data = data_parser.parse_report_v2(content)
            if not report_data:
                stats["unreadable"].append(file_name)
                continue
            
            if not self.skip_all_validation:
                validated_summary, new_skip_state = validation_service.validate_and_prompt(
                    self.root, report_data, file_name, self.log
                )
                if new_skip_state:
                    self.skip_all_validation = True
                report_data = validated_summary
            
            if self.skip_all_validation:
                stats["skipped"].add(file_name)

            report_data["Parsed_FileName"] = self.get_parsed_filename(file_name)
            all_reports_data.append(report_data)
            self.log(f"🔬 ค้นหาข้อมูล (V2)... ผู้ตรวจ: {report_data.get('Examiner_Name')}")
            self.log("-" * 50)

        if stats["processed"] == 0:
            self.log("\n⚠️ ไม่พบไฟล์ที่ประมวลผลได้เลย")
            messagebox.showwarning("เสร็จสิ้น", "ไม่พบไฟล์ .pdf, .doc หรือ .docx ที่อ่านได้")
            self.start_btn.config(text="เริ่มการถอดข้อมูล", state=tk.NORMAL)
            return

        try:
            self.log(f"\n🎉 ดึงข้อมูลเสร็จสิ้น {stats['processed']} ไฟล์. กำลังสร้าง Excel...")
            output_file = os.path.join(folder_path, OUTPUT_EXCEL_FILE)

            excel_service.save_excel_report_v2(
                output_file, all_reports_data, self.log
            )
            
            excel_service.style_excel_workbook(output_file, self.log) 
            self.log(f"✅ บันทึกไฟล์ '{output_file}' เรียบร้อยแล้ว!")
                
        except Exception as e:
            self.log(f"❌ เกิดข้อผิดพลาดร้ายแรงระหว่างการบันทึก Excel: {e}")
            messagebox.showerror("เกิดข้อผิดพลาด Excel", f"ไม่สามารถบันทึกไฟล์ Excel ได้:\n{e}")
            self.start_btn.config(text="เริ่มการถอดข้อมูล", state=tk.NORMAL)
            return
        
        self.start_btn.config(text="เริ่มการถอดข้อมูล", state=tk.NORMAL)

        self.show_summary_popup(stats, len(all_reports_data))

    def show_summary_popup(self, stats, total_items):
        total_files = stats["pdf"] + stats["docx"]
        summary_message = f"การประมวลผลเสร็จสิ้น!\n"
        summary_message += f"--------------------------------\n"
        summary_message += f"ไฟล์ที่พบทั้งหมด: {total_files} ไฟล์\n"
        summary_message += f"  - PDF: {stats['pdf']} ไฟล์\n"
        summary_message += f"  - DOCX/DOC: {stats['docx']} ไฟล์\n\n"
        summary_message += f"ไฟล์ที่ประมวลผล (อ่านได้): {stats['processed']} ไฟล์\n"
        summary_message += f"บันทึกลง Excel: {total_items} รายการ\n"
        summary_message += f"--------------------------------\n\n"
        if stats["unreadable"]:
            summary_message += f"❗️ ไฟล์ที่อ่านไม่ได้:\n" + "\n".join(f"  - {f}" for f in stats["unreadable"]) + "\n\n"
        if stats["skipped"]:
            summary_message += f"⚠️ ไฟล์ที่ข้อมูลไม่ครบ (ผู้ใช้ข้าม):\n" + "\n".join(f"  - {f}" for f in stats["skipped"]) + "\n\n"
        summary_message += f"✅ บันทึกไฟล์ '{OUTPUT_EXCEL_FILE}' เรียบร้อยแล้ว"
        messagebox.showinfo(f"สรุปการทำงาน ({OUTPUT_EXCEL_FILE})", summary_message)