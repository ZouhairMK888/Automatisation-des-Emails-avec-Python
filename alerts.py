import imaplib
import email
from config import IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD
from email_sender import send_personalized_email


def extract_email_body(msg):
    """Safely extract text body from an email"""
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and part.get_payload(decode=True):
                body += part.get_payload(decode=True).decode(errors="ignore")
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            body = payload.decode(errors="ignore")

    return body


def keyword_alert(keyword, alert_recipient):
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
    mail.select("inbox")

    _, messages = mail.search(None, "UNSEEN")

    for eid in messages[0].split():
        _, msg_data = mail.fetch(eid, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        body = extract_email_body(msg)

        if keyword.lower() in body.lower():
            send_personalized_email(
                "System",
                "Alert",
                f"Mot-clé détecté : {keyword}",
                alert_recipient
            )

    mail.logout()
