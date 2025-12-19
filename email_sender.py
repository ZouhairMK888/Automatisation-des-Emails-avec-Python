import smtplib
import os
import mimetypes
from email.message import EmailMessage
from config import SMTP_SERVER, SMTP_PORT, EMAIL_ADDRESS, EMAIL_PASSWORD


def send_personalized_email(first_name, last_name, message_text, recipient, attachment=None):
    msg = EmailMessage()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = recipient
    msg["Subject"] = f"Message pour {first_name} {last_name}"

    msg.set_content(
        f"Bonjour {first_name} {last_name},\n\n{message_text}"
    )

    # =========================
    # ATTACHMENT (FIXED)
    # =========================
    if attachment:
        filename = os.path.basename(attachment)

        mime_type, _ = mimetypes.guess_type(attachment)
        if mime_type is None:
            mime_type = "application/octet-stream"

        maintype, subtype = mime_type.split("/", 1)

        with open(attachment, "rb") as f:
            msg.add_attachment(
                f.read(),
                maintype=maintype,
                subtype=subtype,
                filename=filename
            )

    # =========================
    # SEND EMAIL
    # =========================
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)

    print("✅ Email envoyé avec pièce jointe correcte")