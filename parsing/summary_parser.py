import re
from config import FLAGS, SUMMARY_PATTERNS
from utils.text_utils import format_thai_date

def _find_and_strip(text, pattern_dict, key):
    pattern = pattern_dict.get(key)
    if not pattern:
        return None
    match = re.search(pattern, text, FLAGS)
    if match:
        return match.group(1).strip()
    return None

def parse_summary_data(text):
    data = {}
    
    data["Exam_Date"] = format_thai_date(
        _find_and_strip(text, SUMMARY_PATTERNS, "Exam_Date")
    )
    # (V2 - Round 13) ❗️ ใช้ Regex ที่ดีที่สุด
    data["Examiner_Name"] = _find_and_strip(text, SUMMARY_PATTERNS, "Examiner_Name")
    
    info_block = _find_and_strip(text, SUMMARY_PATTERNS, "Info_Block")
    if not info_block:
        info_block = text
        
    data["Source_Station"] = _find_and_strip(info_block, SUMMARY_PATTERNS, "Block_Source_Station")
    data["Source_Province"] = _find_and_strip(info_block, SUMMARY_PATTERNS, "Block_Source_Province")
    data["Source_Doc"] = _find_and_strip(info_block, SUMMARY_PATTERNS, "Block_Source_Doc")
    
    data["Source_Date"] = format_thai_date(
        _find_and_strip(info_block, SUMMARY_PATTERNS, "Block_Source_Date")
    )
    data["Received_Date"] = format_thai_date(
        _find_and_strip(info_block, SUMMARY_PATTERNS, "Block_Received_Date")
    )
    return data