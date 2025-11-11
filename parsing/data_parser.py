from . import summary_parser
from utils import text_utils

def parse_report_v2(text):
    """
    (V2) "สมอง" ที่ง่ายกว่า
    เรียกใช้ "กล่องเครื่องมือ" และ "กล่องสมอง"
    """
    if not text:
        return None
        
    text = text_utils.convert_thai_to_arabic_numerals(text)
    summary_data = summary_parser.parse_summary_data(text)
    
    return summary_data