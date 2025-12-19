import streamlit as st
import os
import tempfile

from email_sender import send_personalized_email
from filters import advanced_filter
from alerts import keyword_alert
from archive import archive_email
from email_receiver import list_unread_emails


# ======================================================
# PAGE CONFIG
# ======================================================
st.set_page_config(
    page_title="Automatisation des Emails",
    page_icon="📧",
    layout="centered"
)

st.title("📧 Automatisation des Emails avec Python")


# ======================================================
# ENVOI D'EMAIL (AVEC PIECE JOINTE)
# ======================================================
st.header("✉️ Envoi d’un Email Personnalisé")

with st.form("send_email_form"):
    col1, col2 = st.columns(2)

    with col1:
        first_name = st.text_input("Prénom")
        recipient = st.text_input("Destinataire")

    with col2:
        last_name = st.text_input("Nom")

    message = st.text_area("Message")

    attachment = st.file_uploader(
        "Pièce jointe (PDF, image, etc.)",
        type=None
    )

    send_btn = st.form_submit_button("📤 Envoyer")

    if send_btn:
        try:
            attachment_path = None

            if attachment:
                suffix = os.path.splitext(attachment.name)[1]

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix
                ) as tmp:
                    tmp.write(attachment.read())
                    attachment_path = tmp.name

            send_personalized_email(
                first_name,
                last_name,
                message,
                recipient,
                attachment_path
            )

            st.success("✅ Email envoyé avec succès")

        except Exception as e:
            st.error(str(e))


# ======================================================
# RECEPTION DES EMAILS (AFFICHAGE STREAMLIT)
# ======================================================
st.divider()
st.header("📥 Réception des Emails")

if st.button("Afficher les 5 derniers emails non lus"):
    emails = list_unread_emails()

    if not emails:
        st.info("📭 Aucun email non lu")
    else:
        st.subheader("📨 5 derniers emails non lus")

        for e in emails[-5:]:
            with st.container(border=True):
                st.markdown(f"**✉️ Sujet :** {e['subject']}")
                st.markdown(f"**👤 De :** {e['from']}")
                st.markdown(f"**🆔 ID :** {e['id']}")


# ======================================================
# FILTRAGE AVANCÉ
# ======================================================
st.divider()
st.header("🔍 Filtrage Avancé")

sender = st.text_input("Expéditeur")
subject = st.text_input("Sujet")
regex = st.text_input("Regex (corps du message)")

if st.button("Filtrer"):
    try:
        advanced_filter(
            sender or None,
            subject or None,
            regex or None
        )
        st.success("✅ Filtrage effectué (voir résultats)")
    except Exception as e:
        st.error(str(e))


# ======================================================
# SYSTEME D'ALERTE
# ======================================================
st.divider()
st.header("🚨 Système d’Alerte")

keyword = st.text_input("Mot-clé à surveiller")
alert_email = st.text_input("Email de réception de l’alerte")

if st.button("Activer l’alerte"):
    try:
        keyword_alert(keyword, alert_email)
        st.success("🚨 Alerte activée avec succès")
    except Exception as e:
        st.error(str(e))


# ======================================================
# ARCHIVAGE DES EMAILS (INTERFACE COMPLETE)
# ======================================================
st.divider()
st.header("🗂️ Archivage des Emails (Local)")

# Session state for stability
if "emails_to_archive" not in st.session_state:
    st.session_state.emails_to_archive = []

if st.button("🔄 Charger les emails non lus"):
    st.session_state.emails_to_archive = list_unread_emails()

emails = st.session_state.emails_to_archive

if not emails:
    st.info("📭 Aucun email chargé. Cliquez sur *Charger*.")
else:
    email_map = {
        f"{e['subject']} — {e['from']}": e["id"]
        for e in emails
    }

    selected_email = st.selectbox(
        "📨 Sélectionner un email",
        list(email_map.keys())
    )

    category = st.text_input(
        "📁 Catégorie (factures, projets, personnel)"
    )

    if st.button("📂 Archiver localement"):
        try:
            saved_path = archive_email(
                email_map[selected_email],
                category
            )

            st.success(f"✅ Email archivé dans : {saved_path}")

            # Remove archived email from list
            st.session_state.emails_to_archive = [
                e for e in emails if e["id"] != email_map[selected_email]
            ]

        except Exception as e:
            st.error(str(e))
