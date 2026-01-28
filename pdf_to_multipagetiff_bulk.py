import os
from pdf2image import convert_from_path
from PIL import Image
from tqdm import tqdm

# 🔧 Update these paths
pdf_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\PDF_Masking\TIFF\IN"
output_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\PDF_Masking\TIFF\OUT"
poppler_path = r"C:\poppler-25.07.0\Library\bin"

# Create output folder if it doesn't exist
os.makedirs(output_folder, exist_ok=True)

# Get list of all PDF files in the folder
pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith(".pdf")]

# Loop through all PDF files with progress tracking
for filename in tqdm(pdf_files, desc="Converting PDFs to TIFFs", unit="file"):
    pdf_path = os.path.join(pdf_folder, filename)
    tiff_filename = os.path.splitext(filename)[0] + ".tiff"
    tiff_path = os.path.join(output_folder, tiff_filename)

    try:
        images = convert_from_path(pdf_path, poppler_path=poppler_path)
        if images:
            images[0].save(
                tiff_path,
                save_all=True,
                append_images=images[1:],
                compression="tiff_deflate"
            )
        else:
            print(f"⚠️ No images generated from: {filename}")
    except Exception as e:
        print(f"❌ Error converting {filename}: {e}")