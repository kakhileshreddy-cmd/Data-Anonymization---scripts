import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re
import os
import csv

# ✅ Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"C:\Users\kommua\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"

# ✅ Input and output folders
input_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\PDF_Masking\in"
output_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\PDF_Masking\out"
report_file = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\PDF_Masking\masking_report.csv"
os.makedirs(output_folder, exist_ok=True)

# ✅ Improved Regex patterns
patterns = {
    "DATE": r"\b(?:\d{2}[/-]\d{2}[/-]\d{4}|\d{4}[/-]\d{2}[/-]\d{2}|\d{2}-[A-Z]{3}-\d{4})\b",
    "NAME": r"\b(?:SCOTT|TANNER|MCKAY|JESSIE|KAO|TANYA|ELIZABETH|MURLEY)\b",
    "ADDRESS": r"\b\d{1,5}\s+(?:[A-Za-z]+\s?){1,4}\b",
    "PHONE": r"\b(?:\+?\d{1,2}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b",
    "DOCUMENT": r"\b\d{6,}-\d{3}\b",
    "EMAIL": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
    "POSTAL": r"\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b"
}

# ✅ Replacement values
replacements = {
    "DATE": "01/01/1989",
    "NAME": "MASKED_NAME",
    "ADDRESS": "MASKED_VALUE",
    "PHONE": "MASKED_VALUE",
    "DOCUMENT": "MASKED_VALUE",
    "EMAIL": "MASKED_VALUE",
    "POSTAL": "MASKED_VALUE"
}

# ✅ Prepare report
report_data = [["File", "Page", "Masked Type", "Original Text"]]

# ✅ Process all PDFs
for file_name in os.listdir(input_folder):
    if file_name.lower().endswith(".pdf"):
        input_pdf = os.path.join(input_folder, file_name)
        output_pdf = os.path.join(output_folder, f"masked_{file_name}")

        doc = fitz.open(input_pdf)

        for page_num, page in enumerate(doc, start=1):
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes()))
            ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

            for i in range(len(ocr_data['text'])):
                word = ocr_data['text'][i].strip()
                if not word:
                    continue
                x, y, w, h = ocr_data['left'][i], ocr_data['top'][i], ocr_data['width'][i], ocr_data['height'][i]
                rect = fitz.Rect(x, y, x + w, y + h)

                for key, pattern in patterns.items():
                    if re.search(pattern, word, re.IGNORECASE):
                        replacement = replacements[key]
                        page.add_redact_annot(rect, text=replacement, fill=(1, 1, 1))
                        report_data.append([file_name, page_num, key, word])
                        break

            page.apply_redactions()

        doc.save(output_pdf)
        doc.close()

# ✅ Save report
with open(report_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(report_data)

print(f"✅ Masking completed. Output PDFs in '{output_folder}', report saved as '{report_file}'.")