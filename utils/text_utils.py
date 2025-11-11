import re
from config import MONTH_MAP, THAI_NUMERALS, ARABIC_NUMERALS

def convert_thai_to_arabic_numerals(text_str):
    if not text_str:
        return None
    translation_table = str.maketrans(THAI_NUMERALS, ARABIC_NUMERALS)
    return text_str.translate(translation_table)

def format_thai_date(date_str):
    if not date_str:
        return None
    formatted_str = str(date_str)
    
    for full, short in MONTH_MAP.items():
        if full in formatted_str:
            formatted_str = formatted_str.replace(full, short)
            break
            
    parts = formatted_str.split()
    if len(parts) >= 3:
        day = parts[0]
        month = parts[1]
        year = parts[-1]
        
        if len(year) == 4 and year.startswith("25"):
            year_short = year[2:]
        else:
            year_short = year
            
        return f"{day} {month} {year_short}"
    return date_str