"""Notifications. Tout passe par la boîte d'envoi (table outbox) ; envoi réel si SMTP est configuré."""
import smtplib
from email.message import EmailMessage

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config, i18n
from .models import Outbox, now

ACK = {
    "fr": ("Accusé de réception — {ref}", "Bonjour,\n\nNous avons bien reçu votre demande « {title} ».\nVotre numéro de référence : {ref}\n\nConservez-le pour tout suivi. Nous vous répondrons dans les meilleurs délais.\n\nADESEP INTERNATIONAL\n6 Cours de Bohème, 35200 Rennes"),
    "en": ("Acknowledgement — {ref}", "Hello,\n\nWe have received your request \"{title}\".\nYour reference number: {ref}\n\nPlease keep it for any follow-up. We will reply as soon as possible.\n\nADESEP INTERNATIONAL\n6 Cours de Bohème, 35200 Rennes, France"),
    "so": ("Xaqiijinta helitaanka — {ref}", "Salaan,\n\nWaxaan helnay codsigaaga \"{title}\".\nLambarkaaga tixraaca: {ref}\n\nHayso si aad ula socoto. Waxaan kuu soo jawaabi doonnaa sida ugu dhakhsaha badan.\n\nADESEP INTERNATIONAL"),
    "ar": ("إشعار بالاستلام — {ref}", "مرحبًا،\n\nلقد استلمنا طلبك «{title}».\nرقمك المرجعي: {ref}\n\nاحتفظ به لأي متابعة. سنرد عليك في أقرب وقت.\n\nADESEP INTERNATIONAL"),
}


def queue(db: Session, to: str, subject: str, body: str):
    if not to:
        return
    db.add(Outbox(to=to, subject=subject[:255], body=body))
    db.commit()


def queue_ack(db: Session, to: str, ref: str, title: str, lang: str):
    subj, body = ACK.get(lang, ACK["fr"])
    title_t = i18n.t(title, lang)
    queue(db, to, subj.format(ref=ref), body.format(ref=ref, title=title_t))


def queue_internal(db: Session, form, ref: str):
    to = config.NOTIFY_TO
    if to:
        queue(db, to, f"[ADESEP] Nouvelle demande {ref} — {form.title}",
              f"Une nouvelle demande « {form.title} » a été enregistrée : {ref}.\n"
              f"Consultez-la dans l'espace de gestion : {config.SITE_URL}/admin/demandes\n"
              "(Le contenu n'est pas recopié dans cet e-mail pour protéger les données.)")


def flush(db: Session, limit: int = 50) -> tuple[int, int]:
    """Envoie les e-mails en attente. Retourne (envoyés, erreurs). Sans SMTP : (0, 0)."""
    if not config.SMTP_HOST:
        return 0, 0
    sent = err = 0
    pending = db.scalars(select(Outbox).where(Outbox.status == "en_attente").limit(limit)).all()
    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as s:
            s.starttls()
            if config.SMTP_USER:
                s.login(config.SMTP_USER, config.SMTP_PASSWORD)
            for m in pending:
                msg = EmailMessage()
                msg["From"], msg["To"], msg["Subject"] = config.MAIL_FROM, m.to, m.subject
                msg.set_content(m.body)
                try:
                    s.send_message(msg)
                    m.status, m.sent_at = "envoye", now()
                    sent += 1
                except Exception as e:  # noqa: BLE001
                    m.status, m.error = "erreur", str(e)[:500]
                    err += 1
    except Exception as e:  # noqa: BLE001
        for m in pending:
            m.error = f"Connexion SMTP impossible : {e}"[:500]
        err = len(pending)
    db.commit()
    return sent, err
