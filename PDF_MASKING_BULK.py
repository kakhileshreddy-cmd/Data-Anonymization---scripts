import fitz  # PyMuPDF
import re
import os

# Input folder containing PDFs
input_folder = "input_pdfs"
output_folder = "masked_pdfs"
os.makedirs(output_folder, exist_ok=True)

# Regex patterns
date_pattern = r"\b\d{2}/\d{2}/\d{4}\b|\b\d{4}-\d{2}-\d{2}\b"
address_pattern = r"\b\d{1,5}\s+\w+(?:\s\w+)*\s(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Court|Ct|NW|SW|NE|SE)\b"
city_province_pattern = r"\bCalgary\s+AB\b|\b[A-Z][a-z]+,\s+[A-Z]{2}\b"
name_pattern = r"\b(Gregory|Williamson|Beckstead|Wiber|Randall|Andy\s+Cruz)\b"
document_number_pattern = r"\b\d{6,}-\d{3}\b|\b\d{9}[A-Z]?\b"
phone_pattern = r"\b(?:\+?\d{1,2}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b"
email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
postal_code_pattern = r"\b[A-Z]\d[A-Z]\s?\d[A-Z]\d\b"  # Canadian postal code format
# Process all PDFs in the input folder
for file_name in os.listdir(input_folder):
    if file_name.lower().endswith(".pdf"):
        input_pdf = os.path.join(input_folder, file_name)
        output_pdf = os.path.join(output_folder, f"masked_{file_name}")

        doc = fitz.open(input_pdf)

        for page in doc:
            blocks = page.get_text("blocks")
            for b in blocks:
                text = b[4]
                rect = fitz.Rect(b[:4])

                # Apply masking rules
                if re.search(date_pattern, text):
                    page.add_redact_annot(rect, text="01/01/1989", fill=(1, 1, 1))
                elif re.search(address_pattern, text, re.IGNORECASE) or re.search(city_province_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_VALUE", fill=(1, 1, 1))
                elif re.search(name_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_NAME", fill=(1, 1, 1))
                elif re.search(document_number_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_VALUE", fill=(1, 1, 1))
                elif re.search(phone_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_VALUE", fill=(1, 1, 1))
                elif re.search(email_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_VALUE", fill=(1, 1, 1))
                elif re.search(postal_code_pattern, text):
                    page.add_redact_annot(rect, text="MASKED_VALUE", fill=(1, 1, 1))

            page.apply_redactions()

        doc.save(output_pdf)
        doc.close()

print(f"Masking completed. Output files are saved in '{output_folder}'")