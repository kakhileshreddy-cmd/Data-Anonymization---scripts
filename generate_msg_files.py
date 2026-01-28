from win32com.client import Dispatch

def create_msg_file(subject, body, recipient, filename):
    outlook = Dispatch("Outlook.Application")
    mail = outlook.CreateItem(0)  # 0 = olMailItem
    mail.Subject = subject
    mail.Body = body
    mail.To = recipient
    mail.SaveAs(filename, 3)  # 3 = olMSG

emails = [
    {
        "subject": "Project Kickoff Meeting",
        "body": "Hi team,\n\nWe will have our project kickoff meeting on Monday at 10 AM.\n\nBest regards,\nAlice",
        "recipient": "team@example.com",
        "filename": "kickoff_meeting.msg"
    },
    {
        "subject": "Weekly Status Update",
        "body": "Hello,\n\nPlease find attached the weekly status update.\n\nThanks,\nBob",
        "recipient": "manager@example.com",
        "filename": "weekly_update.msg"
    },
    {
        "subject": "Lunch Invitation",
        "body": "Hey,\n\nWould you like to join me for lunch tomorrow?\n\nCheers,\nCharlie",
        "recipient": "dave@example.com",
        "filename": "lunch_invitation.msg"
    }
]

for email in emails:
    create_msg_file(email["subject"], email["body"], email["recipient"], email["filename"])

print("Successfully created .msg files.")
