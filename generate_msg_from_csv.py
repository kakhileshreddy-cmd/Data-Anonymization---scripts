import csv
from win32com.client import Dispatch

def create_msg_file(subject, body, recipient, filename):
    outlook = Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)  # 0 = olMailItem
    mail.Subject = subject
    mail.Body = body
    mail.To = recipient
    mail.SaveAs(filename, 3)  # 3 = olMSG

# Read email data from CSV
with open("emails.csv", newline='', encoding='utf-8') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        create_msg_file(row["subject"], row["body"], row["recipient"], row["filename"])

print("Successfully created .msg files from CSV.")
