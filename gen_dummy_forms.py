
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v3.1 hardened:
- Hardcoded paths/settings
- Enumerates PDFs and logs them
- Modes: AcroForm fill -> overlay by widget rectangles -> coords overlay -> cover-only
- A toggle ALWAYS_OVERLAY_RECTs for guaranteed visible text
- CSV + Excel summary + timestamped log
- DOBs 20–50 years, other fields UPPERCASE, treatment dates blank
"""

import os
import re
import csv
import json
import random
import datetime
from typing import Dict, Any, List, Tuple, Optional

# =============================== USER SETTINGS ===========================================
INPUT_DIR  = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\Projects\FLYWHEEL\H&D\IN"
OUTPUT_DIR = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\Projects\FLYWHEEL\H&D\OUT"
COORDS_DIR = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\Projects\FLYWHEEL\H&D\coords"  # optional; set to "" or None if not used
SAMPLES    = 7                  # number of dummy samples per PDF form (recommend 5–10)
PASSWORD   = None               # password for encrypted PDFs (if any); leave None otherwise
CSV_NAME   = "dummy_summary.csv"
XLSX_NAME  = "dummy_summary.xlsx"
VERBOSE    = True               # console info logging
ALWAYS_OVERLAY_RECTS = True     # if True, overlay text inside field rectangles for guaranteed visibility
# ==========================================================================================

# --- Logging ------------------------------------------------------------------------------
import logging
from logging import Logger

def setup_logger(out_dir: str, verbose: bool = False) -> Logger:
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, f"run_{ts}.log")
    logger = logging.getLogger("gen_dummy_forms")
    logger.setLevel(logging.DEBUG)

    # Reset handlers in case of re-run within same interpreter
    if logger.handlers:
        for h in list(logger.handlers):
            logger.removeHandler(h)

    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    ffmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh.setFormatter(ffmt)
    logger.addHandler(fh)

    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO if verbose else logging.WARNING)
    cfmt = logging.Formatter("%(message)s")
    ch.setFormatter(cfmt)
    logger.addHandler(ch)

    logger.info("=== gen_dummy_forms run started ===")
    logger.info(f"Logging to: {log_path}")
    return logger

# --- PDF libs -----------------------------------------------------------------------------
PDFReader = None
PDFWriter = None

try:
    from pypdf import PdfReader as _PdfReader, PdfWriter as _PdfWriter
    PDFReader = _PdfReader
    PDFWriter = _PdfWriter
    PYPDF_NAME = "pypdf"
except Exception:
    try:
        from PyPDF2 import PdfReader as _PdfReader, PdfWriter as _PdfWriter
        PDFReader = _PdfReader
        PDFWriter = _PdfWriter
        PYPDF_NAME = "PyPDF2"
    except Exception:
        raise RuntimeError("Neither 'pypdf' nor 'PyPDF2' is installed. Please install one of them.")

# ReportLab for overlay creation
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import letter

# Excel export
import pandas as pd

TODAY = datetime.date.today()
MIN_AGE = 20
MAX_AGE = 50

def random_dob(today: datetime.date = TODAY, min_age: int = MIN_AGE, max_age: int = MAX_AGE) -> str:
    min_date = today - datetime.timedelta(days=max_age * 365 + max_age // 4)
    max_date = today - datetime.timedelta(days=min_age * 365 + min_age // 4)
    delta_days = (max_date - min_date).days
    d = min_date + datetime.timedelta(days=random.randint(0, delta_days))
    return d.strftime('%Y-%m-%d')

# --- Data factory -------------------------------------------------------------------------
FIRST_NAMES = ['ALEX','MARIE','JULIEN','EMMA','LUCAS','OLIVIA','NOAH','LIAM','SOPHIE','THOMAS','NATHAN','CHARLOTTE']
LAST_NAMES  = ['MARTIN','TREMBLAY','ROY','GAGNON','COTE','BOUCHER','FORTIN','GAUTHIER','MOREAU','LAMBERT']
COMPANIES   = ['NORDIQUE ASSURANCE','QUEBEC BENEFITS INC','MAPLE SHIELD INSURANCE','ATLANTIC MUTUELLE']
EMPLOYERS   = ['TECHNOVA SOLUTIONS','GRAND RIVER BANK','CELSIUS TELECOM','AURORA SYSTEMS']
SCHOOLS     = ['UNIVERSITE DE MONTREAL','CEGEP DE SHERBROOKE','UNIVERSITE LAVAL','POLYTECHNIQUE MONTREAL']
RELATIONS   = ['CONJOINT','ENFANT','PARENT','AUTRE']

def rand_word(seq: List[str]) -> str:
    return random.choice(seq)

def rand_contract() -> str:
    return f"{random.randint(100000, 999999)}"

def rand_account() -> str:
    return f"{random.randint(1000, 9999)}"

def rand_certificate() -> str:
    return f"{random.randint(10000000, 99999999)}"

def rand_policy_detail() -> str:
    return f"POLICE {random.randint(100000, 999999)} - {rand_word(COMPANIES)}"

def rand_yesno() -> str:
    return rand_word(['OUI','NON'])

def rand_student_status() -> str:
    return rand_word(['AUCUN','TEMPS PLEIN','TEMPS PARTIEL'])

def rand_phone() -> str:
    return f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}"

def rand_postal() -> str:
    letters = "ABCDEFGHIJKLMNOPRSTUVWXYZ"
    return f"{random.choice(letters)}{random.randint(0,9)}{random.choice(letters)} {random.randint(0,9)}{random.choice(letters)}{random.randint(0,9)}"

def generate_record() -> Dict[str, str]:
    participant_name = f"{rand_word(FIRST_NAMES)} {rand_word(LAST_NAMES)}"
    patient_name     = f"{rand_word(FIRST_NAMES)} {rand_word(LAST_NAMES)}"
    student_status   = rand_student_status()
    other_insurance  = rand_yesno()
    accident         = rand_yesno()
    first_placement  = rand_yesno()
    orthodontics     = rand_yesno()
    child_disabled   = rand_yesno()

    record = {
        "N_CONTRAT": rand_contract(),
        "N_COMPTE_DIV": rand_account(),
        "N_CERTIFICAT_IDENTITE": rand_certificate(),
        "EMPLOYEUR": rand_word(EMPLOYERS),
        "ASSUREUR_REGIME": rand_word(COMPANIES),
        "NOM_PARTICIPANT": participant_name,
        "DOB_PARTICIPANT": random_dob(),
        "NOM_PATIENT": patient_name,
        "LIEN": rand_word(RELATIONS),
        "DOB_PATIENT": random_dob(),
        "ENFANT_HANDICAPE": child_disabled,
        "ETUDIANT_STATUT": student_status,
        "ETABLISSEMENT": rand_word(SCHOOLS) if student_status != 'AUCUN' else "",
        "AUTRE_ASSURANCE": other_insurance,
        "DETAILS_AUTRE_ASSURANCE": rand_policy_detail() if other_insurance == 'OUI' else "",
        "ACCIDENT": accident,
        "DATE_ACCIDENT": (TODAY - datetime.timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d') if accident == 'OUI' else "",
        "NATURE_ACCIDENT": "CHUTE SUR GLACE" if accident == 'OUI' else "",
        "ORTHODONTIE": orthodontics,
        "PREMIERE_MISE_EN_BOUCHE": first_placement,
        "DATE_PRECEDENTE": (TODAY - datetime.timedelta(days=random.randint(400, 2500))).strftime('%Y-%m-%d') if first_placement == 'NON' else "",
        "RAISONS_REMPLACEMENT": "USURE ET ENDOMMAGEMENT" if first_placement == 'NON' else "",
        "ADRESSE": f"{random.randint(100, 9999)} RUE EXEMPLE",
        "VILLE": "MONTREAL",
        "PROVINCE": "QC",
        "CODE_POSTAL": rand_postal(),
        "TELEPHONE": rand_phone(),
    }
    for k, v in record.items():
        if v and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            record[k] = v.upper()
    return record

# --- Field heuristics ---------------------------------------------------------------------
DOB_PATTERNS = [r"date.*naissance", r"\bdob\b", r"birth.*date", r"date.*of.*birth"]
TREATMENT_DATE_PATTERNS = [r"date.*traitement", r"treatment.*date"]

def is_dob_field(name: str) -> bool:
    n = name.lower()
    return any(re.search(p, n) for p in DOB_PATTERNS)

def is_treatment_date_field(name: str) -> bool:
    n = name.lower()
    return any(re.search(p, n) for p in TREATMENT_DATE_PATTERNS)

# --- PDF helpers --------------------------------------------------------------------------
def get_fields(reader) -> Dict[str, Any]:
    try:
        return reader.get_fields() or {}
    except Exception:
        return {}

def update_form_fields(writer, page, data: Dict[str, str]) -> None:
    try:
        writer.update_page_form_field_values(page, data)
    except Exception:
        pass

def fill_pdf_acroform(in_pdf: str, out_pdf: str, data: Dict[str, str], logger: Logger,
                      password: Optional[str] = None) -> bool:
    """Try standard AcroForm fill. Return True if fields exist and we wrote output."""
    try:
        reader = PDFReader(in_pdf)
        if getattr(reader, "is_encrypted", False):
            rc = reader.decrypt(password or "")
            logger.info(f"[{os.path.basename(in_pdf)}] Decrypt result: {rc}")

        fields = get_fields(reader)
        if not fields:
            logger.info(f"[{os.path.basename(in_pdf)}] No AcroForm fields found.")
            return False

        writer = PDFWriter()
        for page_num in range(len(reader.pages)):
            page = reader.pages[page_num]
            page_data = {}
            for fld_name in fields.keys():
                if fld_name in data:
                    val = data[fld_name]
                else:
                    if is_dob_field(fld_name):
                        val = random_dob()
                    elif is_treatment_date_field(fld_name):
                        val = ""
                    else:
                        lname = fld_name.lower()
                        if "participant" in lname:
                            val = data["NOM_PARTICIPANT"]
                        elif "patient" in lname:
                            val = data["NOM_PATIENT"]
                        elif "employ" in lname:
                            val = data["EMPLOYEUR"]
                        elif "assur" in lname:
                            val = data["ASSUREUR_REGIME"]
                        elif "contrat" in lname:
                            val = data["N_CONTRAT"]
                        elif "compte" in lname or "div" in lname:
                            val = data["N_COMPTE_DIV"]
                        elif "certificat" in lname or "ident" in lname:
                            val = data["N_CERTIFICAT_IDENTITE"]
                        elif "adresse" in lname:
                            val = data["ADRESSE"]
                        elif "ville" in lname:
                            val = data["VILLE"]
                        elif "province" in lname or "etat" in lname or "state" in lname:
                            val = data["PROVINCE"]
                        elif "postal" in lname or "zip" in lname:
                            val = data["CODE_POSTAL"]
                        elif "tel" in lname or "phone" in lname:
                            val = data["TELEPHONE"]
                        elif "lien" in lname or "relation" in lname:
                            val = data["LIEN"]
                        else:
                            val = data["NOM_PARTICIPANT"]
                    if val and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
                        val = val.upper()
                page_data[fld_name] = val

            update_form_fields(writer, page, page_data)
            writer.add_page(page)

        # Appearance hint
        try:
            writer._root_object.update({'/AcroForm': reader.trailer['/Root']['/AcroForm']})
            writer._root_object['/AcroForm'].update({'/NeedAppearances': True})
        except Exception:
            pass

        with open(out_pdf, "wb") as f:
            writer.write(f)
        logger.info(f"[{os.path.basename(out_pdf)}] AcroForm fill attempted.")
        return True

    except Exception as e:
        logger.warning(f"[{os.path.basename(in_pdf)}] Form-fill failed: {e}")
        return False

# --- Overlay by widget rectangles ---------------------------------------------------------
def extract_widget_rects(reader) -> Dict[int, List[Dict[str, Any]]]:
    """
    Return {page_index: [{'name': 'FieldName', 'rect': (x1,y1,x2,y2)} ...]}
    """
    result: Dict[int, List[Dict[str, Any]]] = {}
    try:
        for i, page in enumerate(reader.pages):
            annots = page.get("/Annots", [])
            items = []
            for a in annots or []:
                try:
                    obj = a.get_object()
                    name = obj.get("/T")
                    rect = obj.get("/Rect")
                    if name and rect and len(rect) == 4:
                        x1, y1, x2, y2 = [float(v) for v in rect]
                        items.append({"name": str(name), "rect": (x1, y1, x2, y2)})
                except Exception:
                    continue
            if items:
                result[i] = items
    except Exception:
        pass
    return result

def overlay_by_widget_rects(in_pdf: str, out_pdf: str, data: Dict[str, str], logger: Logger) -> bool:
    """Draw text values directly inside each field rectangle."""
    try:
        reader = PDFReader(in_pdf)
        rects = extract_widget_rects(reader)
        if not rects:
            logger.info(f"[{os.path.basename(in_pdf)}] No widget rectangles found.")
            return False

        writer = PDFWriter()
        for page_idx in range(len(reader.pages)):
            writer.add_page(reader.pages[page_idx])

        for page_idx, fields in rects.items():
            base_page = reader.pages[page_idx]
            w = float(base_page.mediabox.width)
            h = float(base_page.mediabox.height)

            overlay_texts = []
            for fld in fields:
                name = fld["name"]
                (x1, y1, x2, y2) = fld["rect"]
                x = x1 + 3
                y = y2 - 12  # draw near top inside the field

                if name in data:
                    val = data[name]
                else:
                    if is_treatment_date_field(name):
                        val = ""
                    elif is_dob_field(name):
                        val = random_dob()
                    else:
                        lname = name.lower()
                        if "participant" in lname:
                            val = data["NOM_PARTICIPANT"]
                        elif "patient" in lname:
                            val = data["NOM_PATIENT"]
                        elif "employ" in lname:
                            val = data["EMPLOYEUR"]
                        elif "assur" in lname:
                            val = data["ASSUREUR_REGIME"]
                        elif "contrat" in lname:
                            val = data["N_CONTRAT"]
                        elif "compte" in lname or "div" in lname:
                            val = data["N_COMPTE_DIV"]
                        elif "certificat" in lname or "ident" in lname:
                            val = data["N_CERTIFICAT_IDENTITE"]
                        elif "adresse" in lname:
                            val = data["ADRESSE"]
                        elif "ville" in lname:
                            val = data["VILLE"]
                        elif "province" in lname or "etat" in lname or "state" in lname:
                            val = data["PROVINCE"]
                        elif "postal" in lname or "zip" in lname:
                            val = data["CODE_POSTAL"]
                        elif "tel" in lname or "phone" in lname:
                            val = data["TELEPHONE"]
                        elif "lien" in lname or "relation" in lname:
                            val = data["LIEN"]
                        else:
                            val = data["NOM_PARTICIPANT"]

                if val and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
                    val = str(val).upper()

                overlay_texts.append({"x": x, "y": y, "text": val, "size": 10, "font": "Helvetica"})

            overlay_path = os.path.join(os.path.dirname(out_pdf),
                                        f"__overlay_rects_{os.path.basename(out_pdf)}_{page_idx}.pdf")
            build_overlay_pdf((w, h), overlay_texts, overlay_path)
            overlay_reader = PDFReader(overlay_path)
            overlay_page = overlay_reader.pages[0]
            try:
                writer.pages[page_idx].merge_page(overlay_page)
            except Exception:
                writer.pages[page_idx].mergePage(overlay_page)
            try:
                os.remove(overlay_path)
            except Exception:
                pass

        with open(out_pdf, "wb") as f:
            writer.write(f)

        logger.info(f"[{os.path.basename(out_pdf)}] Overlay by widget rectangles succeeded.")
        return True

    except Exception as e:
        logger.warning(f"[{os.path.basename(in_pdf)}] Overlay by widget rectangles failed: {e}")
        return False

# --- Basic overlay using coords JSON ------------------------------------------------------
def build_overlay_pdf(base_page_size: Tuple[float, float],
                      texts: List[Dict[str, Any]],
                      overlay_pdf_path: str) -> None:
    w, h = base_page_size
    c = canvas.Canvas(overlay_pdf_path, pagesize=(w, h))
    for t in texts:
        font = t.get("font", "Helvetica")
        size = t.get("size", 10)
        c.setFont(font, size)
        c.drawString(float(t["x"]), float(t["y"]), str(t["text"]))
        # Note: no wrapping; adjust coords/size if text might be long
    c.showPage()
    c.save()

def overlay_on_pdf(in_pdf: str, out_pdf: str, coords_json: str, data: Dict[str, str], logger: Logger) -> bool:
    try:
        reader = PDFReader(in_pdf)
        writer = PDFWriter()
        for page_idx in range(len(reader.pages)):
            writer.add_page(reader.pages[page_idx])

        with open(coords_json, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        pages_cfg = cfg.get("pages", [])

        for pcfg in pages_cfg:
            page_index = int(pcfg.get("page_index", 0))
            if page_index >= len(writer.pages):
                continue
            base_page = reader.pages[page_index]
            w = float(base_page.mediabox.width)
            h = float(base_page.mediabox.height)

            overlay_texts = []
            for fld in pcfg.get("fields", []):
                name = fld.get("name", "")
                x = float(fld.get("x", 0))
                y = float(fld.get("y", 0))
                size = float(fld.get("size", 10))
                font = fld.get("font", "Helvetica")

                if is_treatment_date_field(name):
                    val = ""
                elif is_dob_field(name):
                    val = random_dob()
                else:
                    val = data.get(name, data.get("NOM_PARTICIPANT", ""))

                if val and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", val):
                    val = val.upper()
                overlay_texts.append({"x": x, "y": y, "text": val, "size": size, "font": font})

            overlay_path = os.path.join(os.path.dirname(out_pdf),
                                        f"__overlay_{os.path.basename(out_pdf)}_{page_index}.pdf")
            build_overlay_pdf((w, h), overlay_texts, overlay_path)
            overlay_reader = PDFReader(overlay_path)
            overlay_page = overlay_reader.pages[0]
            try:
                writer.pages[page_index].merge_page(overlay_page)  # pypdf
            except Exception:
                writer.pages[page_index].mergePage(overlay_page)   # PyPDF2
            try:
                os.remove(overlay_path)
            except Exception:
                pass

        with open(out_pdf, "wb") as f:
            writer.write(f)
        logger.info(f"[{os.path.basename(out_pdf)}] Overlay succeeded using {os.path.basename(coords_json)}.")
        return True

    except Exception as e:
        logger.warning(f"[{os.path.basename(in_pdf)}] Overlay failed: {e}")
        return False

# --- Fallbacks ----------------------------------------------------------------------------
def cover_only(out_pdf: str, data: Dict[str, str], logger: Logger) -> bool:
    try:
        c = canvas.Canvas(out_pdf, pagesize=letter)
        x = 0.75 * inch
        y = letter[1] - 0.75 * inch
        line_gap = 14
        c.setFont('Helvetica-Bold', 14)
        c.drawString(x, y, 'FORMULAIRE - DONNEES FACTICES (MAJUSCULES)')
        y -= 2 * line_gap
        c.setFont('Helvetica', 10)

        def draw(label, key):
            nonlocal y
            val = data.get(key, "")
            c.drawString(x, y, f"{label}: {val}")
            y -= line_gap

        draw('NOM DU PARTICIPANT', 'NOM_PARTICIPANT')
        draw('DATE DE NAISSANCE (PARTICIPANT)', 'DOB_PARTICIPANT')
        draw('NOM DU PATIENT', 'NOM_PATIENT')
        draw('DATE DE NAISSANCE (PATIENT)', 'DOB_PATIENT')
        draw('EMPLOYEUR', 'EMPLOYEUR')
        draw('ASSUREUR/REGIME', 'ASSUREUR_REGIME')
        draw('N° DE CONTRAT', 'N_CONTRAT')
        draw('N° DE COMPTE/DIV', 'N_COMPTE_DIV')
        draw('N° DE CERTIFICAT/IDENTITE', 'N_CERTIFICAT_IDENTITE')
        draw('ADRESSE', 'ADRESSE')
        draw('VILLE', 'VILLE')
        draw('PROVINCE', 'PROVINCE')
        draw('CODE POSTAL', 'CODE_POSTAL')
        draw('TELEPHONE', 'TELEPHONE')

        c.setFont('Helvetica-Oblique', 9)
        c.drawString(x, y - line_gap, "REMARQUE: AUCUNE DATE DE TRAITEMENT N’EST RENSEIGNEE.")
        c.showPage()
        c.save()
        logger.info(f"[{os.path.basename(out_pdf)}] Cover-only PDF created (visible output).")
        return True
    except Exception as e:
        logger.error(f"[{os.path.basename(out_pdf)}] Cover-only failed: {e}")
        return False

# --- Excel export --------------------------------------------------------------------------
def export_excel(rows: List[Dict[str, Any]], xlsx_path: str, logger: Logger) -> None:
    try:
        df = pd.DataFrame(rows)
        with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Summary")
            ws = writer.sheets["Summary"]
            ws.freeze_panes = "A2"
            for col in ws.columns:
                max_len = max(len(str(cell.value)) if cell.value is not None else 0 for cell in col)
                ws.column_dimensions[col[0].column_letter].width = min(max(12, max_len + 2), 60)
        logger.info(f"[EXCEL] Summary written: {xlsx_path}")
    except Exception as e:
        logger.error(f"[EXCEL] Failed to write {xlsx_path}: {e}")

# --- Orchestration -------------------------------------------------------------------------
def process_form(pdf_path: str,
                 out_dir: str,
                 samples: int,
                 coords_dir: Optional[str],
                 password: Optional[str],
                 rows_accumulator: List[Dict[str, Any]],
                 logger: Logger) -> None:
    base = os.path.splitext(os.path.basename(pdf_path))[0]
    coords_json = os.path.join(coords_dir, f"{base}.json") if coords_dir else None
    has_coords = bool(coords_json) and os.path.exists(coords_json)

    logger.info(f"[FORM] Processing: {pdf_path} | samples={samples}")

    for i in range(1, samples + 1):
        data = generate_record()
        out_pdf = os.path.join(out_dir, f"{base}_SAMPLE_{i:02d}.pdf")

        mode_used = None
        try:
            if has_coords:
                # Overlay by provided coordinates
                ok = overlay_on_pdf(pdf_path, out_pdf, coords_json, data, logger)
                mode_used = "overlay-coords" if ok else "failed-coords"
                if not ok:
                    ok = cover_only(out_pdf, data, logger)
                    mode_used = "cover"
            else:
                # Try AcroForm fill
                ok_fill = fill_pdf_acroform(pdf_path, out_pdf, data, logger, password=password)
                if ALWAYS_OVERLAY_RECTS:
                    # Force overlay by widget rects for visibility (if rects exist)
                    ok_rects = overlay_by_widget_rects(pdf_path, out_pdf, data, logger)
                    mode_used = "acroform+overlay-rects" if ok_rects else ("acroform-only" if ok_fill else None)
                    if not ok_fill and not ok_rects:
                        # Nothing visible yet; fallback to cover
                        ok = cover_only(out_pdf, data, logger)
                        mode_used = "cover"
                else:
                    # Without forced overlay, try overlay rects only if acroform failed
                    if ok_fill:
                        mode_used = "acroform-only"
                    else:
                        ok_rects = overlay_by_widget_rects(pdf_path, out_pdf, data, logger)
                        mode_used = "overlay-rects" if ok_rects else None
                        if not ok_rects:
                            ok = cover_only(out_pdf, data, logger)
                            mode_used = "cover"

        except Exception as e:
            logger.warning(f"[{os.path.basename(pdf_path)}] Processing failed, using cover-only: {e}")
            ok = cover_only(out_pdf, data, logger)
            mode_used = "cover"

        # Record row
        row = dict(data)
        row["SOURCE_FORM"] = os.path.basename(pdf_path)
        row["OUTPUT_PDF"] = os.path.basename(out_pdf)
        row["MODE"] = mode_used or "unknown"
        rows_accumulator.append(row)

        logger.info(f"[OK] {os.path.basename(out_pdf)} ({mode_used})")

def create_test_pdf(path: str) -> None:
    c = canvas.Canvas(path, pagesize=letter)
    c.setFont('Helvetica-Bold', 16)
    c.drawString(72, letter[1] - 72, "TEST BLANK FORM (SELF-TEST)")
    c.setFont('Helvetica', 10)
    c.drawString(72, letter[1] - 100, "Auto-generated for pipeline verification.")
    c.showPage()
    c.save()

def run():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    logger = setup_logger(OUTPUT_DIR, verbose=VERBOSE)
    logger.info(f"Using PDF lib: {PYPDF_NAME}")

    try:
        if SAMPLES < 1:
            raise ValueError("SAMPLES must be >= 1")
        if not os.path.isdir(INPUT_DIR):
            raise FileNotFoundError(f"Input folder '{INPUT_DIR}' not found")

        coords_dir = COORDS_DIR if COORDS_DIR and os.path.isdir(COORDS_DIR) else None

        pdfs = [os.path.join(INPUT_DIR, n) for n in os.listdir(INPUT_DIR) if n.lower().endswith(".pdf")]
        logger.info(f"Found {len(pdfs)} PDF(s) in IN:")
        for p in pdfs:
            logger.info(f" - {p}")

        if not pdfs:
            test_pdf = os.path.join(INPUT_DIR, "SELF_TEST_BLANK.pdf")
            create_test_pdf(test_pdf)
            logger.warning(f"No PDFs found. Created self-test PDF: {test_pdf}")
            pdfs = [test_pdf]

        all_rows: List[Dict[str, Any]] = []

        for pdf_path in pdfs:
            process_form(pdf_path, OUTPUT_DIR, SAMPLES, coords_dir, PASSWORD, all_rows, logger)

        # CSV summary
        csv_path = os.path.join(OUTPUT_DIR, CSV_NAME)
        headers = [
            "SOURCE_FORM", "OUTPUT_PDF", "MODE",
            "N_CONTRAT", "N_COMPTE_DIV", "N_CERTIFICAT_IDENTITE",
            "EMPLOYEUR", "ASSUREUR_REGIME", "NOM_PARTICIPANT", "DOB_PARTICIPANT",
            "NOM_PATIENT", "LIEN", "DOB_PATIENT", "ENFANT_HANDICAPE",
            "ETUDIANT_STATUT", "ETABLISSEMENT", "AUTRE_ASSURANCE",
            "DETAILS_AUTRE_ASSURANCE", "ACCIDENT", "DATE_ACCIDENT", "NATURE_ACCIDENT",
            "ORTHODONTIE", "PREMIERE_MISE_EN_BOUCHE", "DATE_PRECEDENTE", "RAISONS_REMPLACEMENT",
            "ADRESSE", "VILLE", "PROVINCE", "CODE_POSTAL", "TELEPHONE"
        ]
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for r in all_rows:
                for h in headers:
                    r.setdefault(h, "")
                writer.writerow(r)
        logger.info(f"[CSV ] Summary written: {csv_path}")

        # Excel summary
        xlsx_path = os.path.join(OUTPUT_DIR, XLSX_NAME)
        export_excel(all_rows, xlsx_path, logger)

        logger.info(f"[DONE] Generated samples in: {OUTPUT_DIR}")
        logger.info(f"[INFO] PDFs: {len(all_rows)} outputs | Forms processed: {len({r['SOURCE_FORM'] for r in all_rows})}")
        logger.info("=== gen_dummy_forms run completed ===")

    except Exception as e:
        logger.error(f"[FATAL] {e}")
        logger.error("=== run aborted ===")
               print(f"ERROR: {e}")

if __name__ == "__main__":
    random.seed()
