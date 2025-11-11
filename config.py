import re

DEFAULT_FOLDER_PATH = r'D:\0-อาทิตย์-2568\ร่างรายงาน'
OUTPUT_EXCEL_FILE = "Filter_Report_V2.xlsx"
MAIN_SHEET_NAME = "รายงานทั้งหมด"

HEADER_MAPPING = {
    "Parsed_FileName": "เลขที่ไฟล์",
    "Source_Station": "สภ",
    "Source_Province": "จว",
    "Source_Doc": "เลขที่หนังสือ",
    "Source_Date": "ลงวันที่",
    "Received_Date": "ได้รับเมื่อ",
    "Exam_Date": "ตรวจวันที่",
    "Examiner_Name": "ผู้ตรวจ"
}

CRITICAL_FIELDS = ["Source_Station", "Exam_Date"]
VALIDATION_RULES = { "Source_Station": 4, "Exam_Date": 10 }

MONTH_MAP = {
    "มกราคม": "ม.ค.", "กุมภาพันธ์": "ก.พ.", "มีนาคม": "มี.ค.",
    "เมษายน": "เม.ย.", "พฤษภาคม": "พ.ค.", "มิถุนายน": "มิ.ย.",
    "กรกฎาคม": "ก.ค.", "สิงหาคม": "ส.ค.", "กันยายน": "ก.ย.",
    "ตุลาคม": "ต.ค.", "พฤศจิกายน": "พ.ย.", "ธันวาคม": "ธ.ค."
}
THAI_NUMERALS = "๐๑๒๓๔๕๖๗๘๙"
ARABIC_NUMERALS = "0123456789"

FLAGS = re.DOTALL | re.MULTILINE | re.IGNORECASE

SUMMARY_PATTERNS = {
    "Exam_Date": r"วันที่ทำการตรวจพิสูจน์\s+([^\n]+)",
    # (V2 - Round 13) ❗️ Regex ที่ดีที่สุด (ไม่ใช้ "หมายเหตุ")
    "Examiner_Name": r"\(([^)]+)\)\s+(?:นักวิทยาศาสตร์|พันตำรวจโทหญิง|ร้อยตำรวจเอก|ร้อยตำรวจโท)",
    "Info_Block": r"สิ่งที่ได้รับจาก([\s\S]*?)(?:วันที่ทำการตรวจพิสูจน์|จุดประสงค์ในการตรวจพิสูจน์)",
    "Block_Source_Station": r"สภ\.([^\s\n]+)",
    "Block_Source_Province": r"จว\.([^\s\n]+)",
    "Block_Source_Doc": r"ตามหนังสือที่\s+([\s\S]*?)(?=ลง|\d{1,2}\s+(?:ม\.ค\.|มกราคม|ก\.พ\.|กุมภาพันธ์|มี\.ค\.|มีนาคม|เม\.ย\.|เมษายน|พ\.ค\.|พฤษภาคม|มิ\.ย\.|มิถุนายน|ก\.ค\.|กรกฎาคม|ส\.ค\.|สิงหาคม|ก\.ย\.|กันยายน|ต\.ค\.|ตุลาคม|พ\.ย\.|พฤศจิกายน|ธ\.ค\.|ธันวาคม)\s+\d{2,4}|\d{1,2}/\d{1,2}/\d{2,4})",
    "Block_Source_Date": r"ลง([\s\S]*?)ได้รับเมื่อ",
    "Block_Received_Date": r"ได้รับเมื่อ\s+([^\n]+)"
}