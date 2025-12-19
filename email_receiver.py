import imaplib
import email
from config import IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD

def list_unread_emails():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    mail.select("inbox")

    _, messages = mail.search(None, "UNSEEN")

    emails = []
    for eid in messages[0].split():
        _, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        emails.append({
            "id": eid.decode(),
            "from": msg.get("From", ""),
            "subject": msg.get("Subject", "")
        })

    mail.logout()
    return emails

def show_last_5_unread_emails():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    mail.select("inbox")

    _, messages = mail.search(None, "UNSEEN")
    email_ids = messages[0].split()[-5:]

    if not email_ids:
        print("📭 Aucun email non lu")
        return

    for eid in email_ids:
        _, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        print("From :", msg["From"])
        print("Subject :", msg["Subject"])
        print("Date :", msg["Date"])
        print("-" * 40)

    mail.logout()
