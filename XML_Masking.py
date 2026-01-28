import os
import re
import csv
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

# Input and output directories
input_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\XML\Magnum MIB Response XML"
output_folder = r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\XML\Magnum MIB Response XML\mib_response_masked"
os.makedirs(output_folder, exist_ok=True)

# Tags to mask and transform
tags_to_mask = {"Prefix", "Suffix", "Occupation", "Gender"}
name_tags = ["FirstName", "MiddleName", "LastName"]
birthdate_tag = "BirthDate"
partykey_tag = "PartyKey"

# Load dummy names from CSV
dummy_names = []
with open(r"C:\Users\kommua\Documents\Akhilesh_Docs_TDM\py_scripts\dummy_names.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        dummy_names.append((row["FirstName"], row["MiddleName"], row["LastName"]))

# Dictionary to store PartyKey to dummy name mapping
partykey_to_name = {}
name_index = 0

# Regex-based masking
def mask_text_with_regex(tag, text):
    if not text:
        return text
    if tag == "Gender" and re.match(r"(?i)male|female|other", text):
        return "*" * len(text)
    if tag in tags_to_mask:
        return re.sub(r"\S", "*", text)
    return text

# Add 10 days to birth date
def add_days_to_date(date_str, days=10):
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        new_date = date_obj + timedelta(days=days)
        return new_date.strftime("%Y-%m-%d")
    except Exception:
        return date_str

# Recursive element processor
def process_element(element, current_partykey):
    global name_index
    for child in element:
        tag_name = child.tag.split('}')[-1]
        if tag_name == partykey_tag and child.text:
            current_partykey[0] = child.text
            if current_partykey[0] not in partykey_to_name:
                partykey_to_name[current_partykey[0]] = dummy_names[name_index % len(dummy_names)]
                name_index += 1
        elif tag_name in name_tags and child.text and current_partykey[0] in partykey_to_name:
            idx = name_tags.index(tag_name)
            child.text = re.sub(r"\S+", partykey_to_name[current_partykey[0]][idx], child.text)
        elif tag_name in tags_to_mask and child.text:
            child.text = mask_text_with_regex(tag_name, child.text)
        elif tag_name == birthdate_tag and child.text:
            child.text = add_days_to_date(child.text)
        process_element(child, current_partykey)

# Process each XML file
for filename in os.listdir(input_folder):
    if filename.lower().endswith(".xml"):
        file_path = os.path.join(input_folder, filename)
        tree = ET.parse(file_path)
        root = tree.getroot()
        current_partykey = [None]
        process_element(root, current_partykey)
        output_path = os.path.join(output_folder, filename)
        tree.write(output_path, encoding="utf-8", xml_declaration=True)
