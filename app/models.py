"""Tables fixes : utilisateurs, journal, formulaires reçus, pages, traductions, boîte d'envoi."""
from datetime import date, datetime, timezone

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(200), default="")
    role: Mapped[str] = mapped_column(String(40))
    password_hash: Mapped[str] = mapped_column(String(200))
    totp_secret: Mapped[str] = mapped_column(String(64), default="")
    totp_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    antenna_id: Mapped[int | None] = mapped_column(Integer, nullable=True)  # responsable d'antenne
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=True)
    failed_logins: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    user_email: Mapped[str] = mapped_column(String(255), default="")
    action: Mapped[str] = mapped_column(String(60))
    target: Mapped[str] = mapped_column(String(120), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    ip: Mapped[str] = mapped_column(String(64), default="")


class Submission(Base):
    """Toute demande envoyée par un formulaire public."""
    __tablename__ = "submissions"
    id: Mapped[int] = mapped_column(primary_key=True)
    reference: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    form_type: Mapped[str] = mapped_column(String(40), index=True)
    confidential: Mapped[bool] = mapped_column(Boolean, default=False)
    lang: Mapped[str] = mapped_column(String(5), default="fr")
    data: Mapped[dict] = mapped_column(JSON)
    email: Mapped[str] = mapped_column(String(255), default="", index=True)
    status: Mapped[str] = mapped_column(String(30), default="nouveau")
    assigned_to: Mapped[str] = mapped_column(String(255), default="")
    internal_note: Mapped[str] = mapped_column(Text, default="")
    consent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)
    retention_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class Page(Base):
    """Pages institutionnelles éditables depuis l'administration."""
    __tablename__ = "pages"
    __table_args__ = (UniqueConstraint("slug", "lang"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), index=True)
    lang: Mapped[str] = mapped_column(String(5), default="fr")
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text, default="")
    body: Mapped[str] = mapped_column(Text, default="")  # Markdown simple
    section: Mapped[str] = mapped_column(String(40), default="")
    status: Mapped[str] = mapped_column(String(20), default="publie")  # brouillon | publie | a_confirmer
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class Translation(Base):
    """Surcharges de traduction modifiables depuis l'administration."""
    __tablename__ = "translations"
    __table_args__ = (UniqueConstraint("key", "lang"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    key: Mapped[str] = mapped_column(String(120), index=True)
    lang: Mapped[str] = mapped_column(String(5))
    value: Mapped[str] = mapped_column(Text)


class Outbox(Base):
    """E-mails à envoyer. Envoyés si SMTP est configuré, sinon conservés ici."""
    __tablename__ = "outbox"
    id: Mapped[int] = mapped_column(primary_key=True)
    to: Mapped[str] = mapped_column(String(255))
    subject: Mapped[str] = mapped_column(String(255))
    body: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="en_attente")  # en_attente | envoye | erreur
    error: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ApiToken(Base):
    __tablename__ = "api_tokens"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    token_hash: Mapped[str] = mapped_column(String(128), unique=True)
    created_by: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class RateHit(Base):
    """Compteur anti-abus (formulaires, connexions) par adresse IP hachée."""
    __tablename__ = "rate_hits"
    id: Mapped[int] = mapped_column(primary_key=True)
    bucket: Mapped[str] = mapped_column(String(40), index=True)
    key: Mapped[str] = mapped_column(String(128), index=True)
    at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class Sequence(Base):
    __tablename__ = "sequences"
    name: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[int] = mapped_column(Integer, default=0)


class Cotisation(Base):
    """Historique des cotisations d'un adhérent (module membres)."""
    __tablename__ = "cotisations"
    id: Mapped[int] = mapped_column(primary_key=True)
    membre_id: Mapped[int] = mapped_column(Integer, index=True)
    annee: Mapped[int] = mapped_column(Integer)
    montant: Mapped[float] = mapped_column(Numeric(12, 2))
    devise: Mapped[str] = mapped_column(String(5), default="EUR")
    date_paiement: Mapped[date] = mapped_column(Date)
    mode: Mapped[str] = mapped_column(String(40), default="")
    reference: Mapped[str] = mapped_column(String(120), default="")
    created_by: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class Assemblee(Base):
    """Assemblée générale ordinaire / extraordinaire ou conseil d'administration."""
    __tablename__ = "assemblees"
    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(10))  # AGO | AGE | CA
    titre: Mapped[str] = mapped_column(String(200))
    date_reunion: Mapped[datetime] = mapped_column(DateTime)
    lieu: Mapped[str] = mapped_column(String(200), default="")
    ordre_du_jour: Mapped[str] = mapped_column(Text, default="")
    statut: Mapped[str] = mapped_column(String(30), default="préparation")  # préparation | convoquée | tenue | PV signé
    convoquee_le: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    pv_notes: Mapped[str] = mapped_column(Text, default="")
    created_by: Mapped[str] = mapped_column(String(255), default="")


class Presence(Base):
    __tablename__ = "presences"
    __table_args__ = (UniqueConstraint("assemblee_id", "membre_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    assemblee_id: Mapped[int] = mapped_column(Integer, index=True)
    membre_id: Mapped[int] = mapped_column(Integer)
    mode: Mapped[str] = mapped_column(String(20))  # présent | représenté | absent
    mandataire_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Resolution(Base):
    __tablename__ = "resolutions"
    id: Mapped[int] = mapped_column(primary_key=True)
    assemblee_id: Mapped[int] = mapped_column(Integer, index=True)
    ordre: Mapped[int] = mapped_column(Integer, default=1)
    texte: Mapped[str] = mapped_column(Text)
    majorite: Mapped[str] = mapped_column(String(20), default="simple")  # simple | deux_tiers
    pour: Mapped[int] = mapped_column(Integer, default=0)
    contre: Mapped[int] = mapped_column(Integer, default=0)
    abstention: Mapped[int] = mapped_column(Integer, default=0)
    resultat: Mapped[str] = mapped_column(String(30), default="")


class DossierEvent(Base):
    """Historique d'un dossier humanitaire : démarches, correspondances, décisions, changements d'étape."""
    __tablename__ = "dossier_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    dossier_id: Mapped[int] = mapped_column(Integer, index=True)
    at: Mapped[datetime] = mapped_column(DateTime, default=now)
    user_email: Mapped[str] = mapped_column(String(255), default="")
    type: Mapped[str] = mapped_column(String(30))
    texte: Mapped[str] = mapped_column(Text, default="")


class PortalAccount(Base):
    """Espace personnel d'un adhérent ou d'un bénévole. Créé uniquement sur invitation d'un administrateur."""
    __tablename__ = "portal_accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    membre_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    benevole_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), default="")
    invite_hash: Mapped[str] = mapped_column(String(128), default="", index=True)
    invite_expires: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    failed_logins: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_by: Mapped[str] = mapped_column(String(255), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    last_login: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
