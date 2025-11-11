import re
from pypdf import PdfReader
import docx
import pypandoc
import os
import sys

# (นำเข้า "กล่อง" แผน A - สำหรับ Windows เท่านั้น)
if sys.platform == "win32":
    try:
        import win32com.client
    except ImportError:
        print("Warning: 'pywin32' not installed. .doc support will rely on pypandoc.")

def _pre_clean_text(text):
    if not text:
        return None
    # (V2 - Round 10) เพิ่มการกรอง "หัวกระดาษ"
    text = re.sub(r"รายงานการตรวจพิสูจน์ที่\s+ป.*?แผ่นที่.*?\n", "", text, flags=re.IGNORECASE)
    text = re.sub(r"แผ่นที่\s*\d+/\d+", "", text, flags=re.IGNORECASE)
    text = re.sub(r'[ \t\v\f]+', ' ', text)
    text = re.sub(r'\n{2,}', '\n', text)
    return text.strip()

def extract_text_from_pdf(pdf_file_path):
    try:
        with open(pdf_file_path, "rb") as file:
            reader = PdfReader(file)
            full_text = ""
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
            return _pre_clean_text(full_text)
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

def extract_text_from_docx(docx_file_path):
    try:
        doc = docx.Document(docx_file_path)
        full_text_list = [para.text for para in doc.paragraphs if para.text]
        full_text = "\n".join(full_text_list)
        return _pre_clean_text(full_text)
    except Exception as e:
        print(f"Error reading DOCX: {e}")
        return None

def extract_text_from_doc_win32(doc_file_path):
    """
    (แผน A) ใช้ MS Word (ผ่าน pywin32) เพื่ออ่าน .doc
    นี่คือวิธีที่เสถียรที่สุดบน Windows
    """
    try:
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(os.path.abspath(doc_file_path))
        full_text = doc.Content.Text
        doc.Close(False)
        word.Quit()
        return _pre_clean_text(full_text)
    except Exception as e:
        print(f"Error reading .doc with pywin32 (Plan A): {e}")
        # (พยายามปิด Word ถ้ายังค้าง)
        try:
            doc.Close(False)
            word.Quit()
        except:
            pass
        return None # ❗️ คืน None เพื่อให้ไป "แผน B"

def extract_text_from_doc_pandoc(doc_file_path):
    """
    (แผน B) ใช้ pypandoc
    นี่คือแผนสำรอง (Fallback)
    """
    try:
        output = pypandoc.convert_file(doc_file_path, 'plain', format='doc')
        return _pre_clean_text(output)
    except Exception as e:
        print(f"Error reading .doc with pypandoc (Plan B): {e}")
        return None

def read_word_file(file_path):
    """
    (FRv.03) "กล่อง" ที่ฉลาดขึ้น
    """
    _, ext = os.path.splitext(file_path)
    
    if ext.lower() == ".docx":
        return extract_text_from_docx(file_path)
    
    elif ext.lower() == ".doc":
        content = None
        
        # (ลอง แผน A ก่อน ถ้าเป็น Windows และมี pywin32)
        if sys.platform == "win32" and 'win32com' in sys.modules:
            print(f"... (FRv.03) กำลังอ่าน .doc (แผน A: pywin32)...")
            content = extract_text_from_doc_win32(file_path)
            
        # (ถ้า แผน A ล้มเหลว หรือ ไม่ใช่ Windows)
        if content is None:
            print(f"... (FRv.03) กำลังอ่าน .doc (แผน B: pypandoc)...")
            content = extract_text_from_doc_pandoc(file_path)
            
        return content
    
    return None