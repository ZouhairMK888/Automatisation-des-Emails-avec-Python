import imaplib
import email
import re
from config import IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD


def advanced_filter(sender=None, subject=None, body_regex=None):
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    mail.select("inbox")

    _, messages = mail.search(None, "ALL")

    for eid in messages[0].split():
        _, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        if sender and sender not in msg.get("From", ""):
            continue

        if subject and subject not in msg.get("Subject", ""):
            continue

        body = ""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body += part.get_payload(decode=True).decode(errors="ignore")
        else:
            body = msg.get_payload(decode=True).decode(errors="ignore")

        if body_regex and not re.search(body_regex, body):
            continue

        print("📌 Email filtré :", msg["Subject"])

    mail.logout()
