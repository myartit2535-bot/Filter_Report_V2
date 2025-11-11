import os
import json
from services import file_reader_service
from parsing import data_parser

TEST_DATA_DIR = "tests/test_data"
EXPECTED_DIR = "tests/expected_results"

def generate_snapshots():
    print(f"--- 🚀 (FRv.02) เริ่มสร้าง Snapshots จาก '{TEST_DATA_DIR}' ---")
    
    if not os.path.exists(EXPECTED_DIR):
        os.makedirs(EXPECTED_DIR)
        
    test_files = [f for f in os.listdir(TEST_DATA_DIR) if f.endswith((".doc", ".docx", ".pdf"))]
    
    if not test_files:
        print(f"⚠️ ไม่พบไฟล์ทดสอบใน '{TEST_DATA_DIR}'")
        return

    generated_count = 0
    for file_name in test_files:
        file_path = os.path.join(TEST_DATA_DIR, file_name)
        
        if file_name.endswith(".pdf"):
            content = file_reader_service.extract_text_from_pdf(file_path)
        else:
            content = file_reader_service.read_word_file(file_path)
            
        if not content:
            print(f"❌ ไม่สามารถอ่าน: {file_name}")
            continue
            
        # (เรียก "สมอง" V2)
        report_data = data_parser.parse_report_v2(content)
        
        # (สร้าง JSON "ผลลัพธ์ที่คาดหวัง" - แบบง่าย)
        json_file_name = os.path.splitext(file_name)[0] + ".json"
        json_path = os.path.join(EXPECTED_DIR, json_file_name)
        
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                # (V2 จะบันทึกเฉพาะ summary_data)
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            print(f"✅ สร้าง Snapshot สำเร็จ: {json_file_name}")
            generated_count += 1
        except Exception as e:
            print(f"❌ ล้มเหลวในการเขียน JSON: {json_file_name} (Error: {e})")

    print(f"\n--- 🎉 สร้าง Snapshot เสร็จสิ้น {generated_count} ไฟล์ ---")

if __name__ == "__main__":
    generate_snapshots()