import pandas as pd
from config import *
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

def save_excel_report_v2(output_file, all_reports_data, log_callback):
    """
    (V2) สร้างชีตหลัก และชีตย่อยตามชื่อผู้ตรวจ
    """
    log_callback(f"... (กำลังสร้างไฟล์: {OUTPUT_EXCEL_FILE}) ...")
    
    df = pd.DataFrame(all_reports_data)
    
    # (จัดเรียงและเปลี่ยนชื่อคอลัมน์หลัก)
    python_columns = list(HEADER_MAPPING.keys())
    existing_columns = [col for col in python_columns if col in df.columns]
    df = df[existing_columns]
    df.rename(columns=HEADER_MAPPING, inplace=True)

    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # 1. บันทึกชีตหลัก
        df.to_excel(writer, sheet_name=MAIN_SHEET_NAME, index=False)
        log_callback(f"... (กำลังบันทึกชีตหลัก: {MAIN_SHEET_NAME}) ...")

        # 2. ค้นหาชื่อผู้ตรวจและสร้างชีตย่อย
        examiner_col_name = HEADER_MAPPING.get("Examiner_Name", "ผู้ตรวจ")
        
        if examiner_col_name in df.columns:
            unique_examiners = df[examiner_col_name].dropna().unique()
            log_callback(f"พบผู้ตรวจ {len(unique_examiners)} คน... กำลังสร้างชีตย่อย...")
            
            for examiner in unique_examiners:
                examiner_df = df[df[examiner_col_name] == examiner]
                
                # (V2 - Round 22/25) ทำความสะอาดชื่อชีต
                sheet_name = re.sub(r'\s+', ' ', str(examiner)).strip()[:31]
                
                if sheet_name:
                    examiner_df.to_excel(writer, sheet_name=sheet_name, index=False)
                    log_callback(f"... (กำลังบันทึกชีต: {sheet_name}) ...")
    
    log_callback("... (บันทึก Excel เสร็จสิ้น) ...")

def style_excel_workbook(output_file, log_callback):
    """
    (V2) จัดรูปแบบชีตทั้งหมด (ฟอนต์, ขนาด, ไม่ตัดคำ)
    """
    log_callback("... (กำลังจัดรูปแบบ Excel ทั้งหมด) ...")
    wb = load_workbook(output_file)
    
    font_header = Font(name='TH Sarabun New', size=18, bold=True)
    font_data = Font(name='TH Sarabun New', size=16, bold=False)
    font_data_bold_first_col = Font(name='TH Sarabun New', size=16, bold=True)
    align_no_wrap = Alignment(wrap_text=False, vertical='top')

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        log_callback(f"... (กำลังจัดรูปแบบชีต: {sheet_name}) ...")
        column_widths = {}

        for col_num, cell in enumerate(ws[1], 1):
            cell.font = font_header
            column_widths[col_num] = len(str(cell.value)) + 5

        for row in ws.iter_rows(min_row=2):
            for col_num, cell in enumerate(row, 1):
                length = len(str(cell.value))
                if length > column_widths.get(col_num, 0):
                    column_widths[col_num] = length + 2
                
                cell.alignment = align_no_wrap
                if col_num == 1:
                    cell.font = font_data_bold_first_col
                else:
                    cell.font = font_data

        for col_num, width in column_widths.items():
            ws.column_dimensions[get_column_letter(col_num)].width = max(width, 18)
    
    wb.save(output_file)