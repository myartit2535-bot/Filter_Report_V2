import pytest
import os
import json
from services import file_reader_service
from parsing import data_parser

TEST_DATA_DIR = "tests/test_data"
EXPECTED_DIR = "tests/expected_results"

def get_test_cases():
    test_cases = []
    if not os.path.exists(TEST_DATA_DIR) or not os.path.exists(EXPECTED_DIR):
        print("Warning: Skipping tests. 'test_data' or 'expected_results' directory not found.")
        return []

    for file_name in os.listdir(TEST_DATA_DIR):
        if not file_name.endswith((".doc", ".docx", ".pdf")):
            continue
            
        base_name = os.path.splitext(file_name)[0]
        json_file = base_name + ".json"
        json_path = os.path.join(EXPECTED_DIR, json_file)
        
        if os.path.exists(json_path):
            test_cases.append((
                os.path.join(TEST_DATA_DIR, file_name),
                json_path
            ))
    return test_cases

@pytest.mark.parametrize("file_path, expected_json_path", get_test_cases())
def test_parser_regression_v2(file_path, expected_json_path):
    """
    (V2) การทดสอบนี้จะทดสอบ *เฉพาะ* ข้อมูลสรุป (Sheet 1)
    """
    
    if file_path.endswith(".pdf"):
        content = file_reader_service.extract_text_from_pdf(file_path)
    else:
        content = file_reader_service.read_word_file(file_path)
        
    assert content is not None, f"ไม่สามารถอ่านไฟล์ทดสอบ: {file_path}"
    
    # (รัน "สมอง" V2)
    actual_result = data_parser.parse_report_v2(content)
    
    with open(expected_json_path, 'r', encoding='utf-8') as f:
        expected_result = json.load(f)
        
    # (V2) ❗️ เปรียบเทียบเฉพาะข้อมูลสรุป
    assert actual_result == expected_result, f"ข้อมูลสรุป (Sheet 1) ไม่ตรงกันในไฟล์: {file_path}"