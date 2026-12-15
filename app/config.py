"""Configuration lue depuis les variables d'environnement. Aucun secret dans le code."""
import os
import secrets


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in ("1", "true", "yes", "on")


ENV = os.getenv("APP_ENV", "development")  # development | test | production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./adesep.db")
# Supabase/Render fournissent parfois "postgres://" : SQLAlchemy veut "postgresql+psycopg://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

SECRET_KEY = os.getenv("SECRET_KEY") or ""
if not SECRET_KEY:
    if ENV == "production":
        raise RuntimeError("SECRET_KEY est obligatoire en production.")
    SECRET_KEY = secrets.token_hex(32)

SITE_URL = os.getenv("SITE_URL", "http://localhost:8000").rstrip("/")
COOKIE_SECURE = _bool("COOKIE_SECURE", ENV == "production")
# Site privé (version de test) : protège tout le site public par un mot de passe partagé
PREVIEW_PASSWORD = os.getenv("PREVIEW_PASSWORD", "")

# Messagerie : si SMTP_HOST est vide, les e-mails restent dans la boîte d'envoi (table outbox)
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
MAIL_FROM = os.getenv("MAIL_FROM", "contact@adesep-international.org")
NOTIFY_TO = os.getenv("NOTIFY_TO", "")  # adresse interne qui reçoit les alertes

# Paiements : désactivés tant que l'association, le compte bancaire et le prestataire ne sont pas validés
PAYMENTS_ENABLED = _bool("PAYMENTS_ENABLED", False)
HELLOASSO_URL = os.getenv("HELLOASSO_URL", "")

# Identité administrative : vide = « en attente » affiché sur le site
RNA_NUMBER = os.getenv("RNA_NUMBER", "")
SIRET_NUMBER = os.getenv("SIRET_NUMBER", "")

LANGS = ["fr", "en", "so", "ar"]
RTL_LANGS = {"ar"}
DEFAULT_LANG = "fr"

LOGIN_MAX_ATTEMPTS = 5
LOGIN_LOCK_MINUTES = 15
FORM_MIN_SECONDS = 3  # un humain met plus de 3 s à remplir un formulaire
FORM_RATE_PER_HOUR = 20

# Seuil (en euros) au-delà duquel une opération financière exige une seconde validation
FIN_DOUBLE_VALIDATION_EUR = float(os.getenv("FIN_DOUBLE_VALIDATION_EUR", "1000"))
