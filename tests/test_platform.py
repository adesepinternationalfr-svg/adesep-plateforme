"""Tests de bout en bout — données fictives uniquement.

Lancer : pytest -q
"""
import io
import os
import re
import tempfile
import time

_DB = tempfile.mktemp(suffix=".db")
os.environ.update(DATABASE_URL=f"sqlite:///{_DB}", SECRET_KEY="test-secret", APP_ENV="test",
                  NOTIFY_TO="alertes@example.org", COOKIE_SECURE="false")

import pyotp  # noqa: E402
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from openpyxl import load_workbook  # noqa: E402
from sqlalchemy import select  # noqa: E402

from app import config  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.entities import MODELS  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Outbox, Submission, User  # noqa: E402
from app.security import hash_password  # noqa: E402
from app.seed import init_db  # noqa: E402

init_db()

config.FORM_MIN_SECONDS = 0  # les tests remplissent les formulaires instantanément
PW = "Test-Motdepasse-2026!"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def csrf_of(html: str) -> str:
    return re.search(r'name="csrf" value="([^"]+)"', html).group(1)


def ts_of(html: str) -> str:
    return re.search(r'name="ts" value="([^"]+)"', html).group(1)


def make_user(email, role, totp=True, antenna_id=None):
    with SessionLocal() as db:
        u = db.scalar(select(User).where(User.email == email)) or User(email=email)
        u.role, u.password_hash, u.must_change_password, u.active = role, hash_password(PW), False, True
        u.totp_secret, u.totp_enabled, u.antenna_id = pyotp.random_base32(), totp, antenna_id
        u.failed_logins, u.locked_until = 0, None
        db.add(u)
        db.commit()
        return u.totp_secret


def login(email, role, antenna_id=None) -> TestClient:
    secret = make_user(email, role, antenna_id=antenna_id)
    login.n = getattr(login, "n", 0) + 1
    c = TestClient(app, headers={"x-forwarded-for": f"198.51.100.{login.n}"})
    c.__enter__()
    html = c.get("/admin/connexion").text
    r = c.post("/admin/connexion", data={"csrf": csrf_of(html), "email": email, "password": PW}, follow_redirects=False)
    assert r.headers["location"] == "/admin/2fa"
    html = c.get("/admin/2fa").text
    r = c.post("/admin/2fa", data={"csrf": csrf_of(html), "code": pyotp.TOTP(secret).now()}, follow_redirects=False)
    assert r.headers["location"] == "/admin/"
    return c


def submit(c, key, data, lang="fr", **extra):
    html = c.get(f"/{lang}/formulaire/{key}").text
    payload = {"csrf": csrf_of(html), "ts": ts_of(html), "consent": "on", **data, **extra}
    return c.post(f"/{lang}/formulaire/{key}", data=payload)


def admin_post(c, url, data):
    html = c.get("/admin/").text
    return c.post(url, data={"csrf": csrf_of(html), **data}, follow_redirects=False)


# ------------------------------------------------------------------ site public

def test_all_pages_all_languages(client):
    slugs = ["qui-sommes-nous", "statuts", "missions", "programmes", "antennes", "faire-un-don", "confidentialite",
             "protection-enfants", "cookies", "mentions-legales", "faq", "transparence", "gouvernance"]
    for lang in ("fr", "en", "so", "ar"):
        assert client.get(f"/{lang}/").status_code == 200
        for s in slugs:
            r = client.get(f"/{lang}/{s}")
            assert r.status_code == 200, (lang, s)
    ar = client.get("/ar/").text
    assert 'dir="rtl"' in ar and 'lang="ar"' in ar
    assert "Faire un don" not in client.get("/en/").text.split("<main")[0]  # menu traduit
    assert "Donate" in client.get("/en/").text


def test_statuts_complete_and_identity_honest(client):
    html = client.get("/fr/statuts").text
    for n in range(1, 22):
        assert f"Article {n} " in html or f"Article {n} —" in html, n
    qui = client.get("/fr/qui-sommes-nous").text
    assert "En attente de confirmation officielle" in qui and "A-6-O0FTVDNWW" in qui


def test_antennes_never_claimed_registered(client):
    html = client.get("/fr/antennes").text
    assert "Projet d&#39;implantation" in html
    assert "Enregistrement local justifié" not in html


def test_mobile_ready(client):
    html = client.get("/fr/").text
    css = client.get("/static/css/site.css").text
    assert 'name="viewport"' in html and "@media (max-width:900px)" in css
    assert 'class="menu-btn"' in html


def test_search_and_seo(client):
    assert "Nos statuts" in client.get("/fr/recherche?q=dissolution").text
    from xml.etree import ElementTree as ET
    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    urls = [node.text for node in ET.fromstring(sitemap.text).findall("s:url/s:loc", ns)]
    for lang in config.LANGS:
        assert f"{config.SITE_URL}/{lang}/" in urls
        assert f"{config.SITE_URL}/{lang}/statuts" in urls
    assert all(not any(part in url for part in ("/formulaire/", "/espace/", "/espace", "/admin", "/api/", "/verif/")) for url in urls)
    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    for directive in ("Disallow: /admin", "Disallow: /api", "Disallow: /*/espace/", "Disallow: /*/formulaire/", "Disallow: /verif/"):
        assert directive in robots.text
    assert f"Sitemap: {config.SITE_URL}/sitemap.xml" in robots.text
    assert '"@type":"NGO"' in client.get("/fr/").text


# ------------------------------------------------------------------ formulaires

def test_aid_request_fictive(client):
    r = submit(client, "aide", {"nom": "Testeur", "prenom": "Fictif", "email": "fictif@example.org", "pays": "Djibouti",
                                "nature": "Aide alimentaire", "situation": "Situation fictive de test", "urgence": "Moyen", "majeur": "on"})
    assert r.status_code == 200
    ref = re.search(r"ADS-AID-\d{4}-\d{5}-[0-9A-F]{4}", r.text).group(0)
    with SessionLocal() as db:
        s = db.scalar(select(Submission).where(Submission.reference == ref))
        assert s.confidential and s.data["pays"] == "Djibouti" and s.retention_until
        assert db.scalar(select(Outbox).where(Outbox.to == "fictif@example.org", Outbox.subject.contains(ref)))  # accusé
        assert db.scalar(select(Outbox).where(Outbox.to == "alertes@example.org", Outbox.subject.contains(ref)))  # alerte interne


def test_form_translated_ack_in_somali(client):
    r = submit(client, "contact", {"nom": "Cali", "prenom": "Test", "email": "so@example.org", "sujet": "Su'aal", "message": "Tijaabo"}, lang="so")
    assert "Lambarkaaga tixraaca" in r.text
    with SessionLocal() as db:
        assert db.scalar(select(Outbox).where(Outbox.to == "so@example.org")).subject.startswith("Xaqiijinta")


def test_server_validation(client):
    r = submit(client, "adhesion", {"nom": "", "prenom": "X", "email": "pas-un-email", "pays": "France", "type_adhesion": "Inventé", "motivation": "x"})
    assert r.status_code == 422
    assert "Champ obligatoire." in r.text and "Adresse e-mail invalide." in r.text and "Choix invalide." in r.text


def test_honeypot_and_speed_trap(client):
    with SessionLocal() as db:
        before = db.query(Submission).count()
    r = submit(client, "contact", {"nom": "Bot", "prenom": "Bot", "email": "bot@example.org", "sujet": "x", "message": "x"}, website="http://spam")
    assert r.status_code == 200 and "—" in r.text
    config.FORM_MIN_SECONDS = 3
    r = submit(client, "contact", {"nom": "Bot", "prenom": "Bot", "email": "bot@example.org", "sujet": "x", "message": "x"})
    config.FORM_MIN_SECONDS = 0
    with SessionLocal() as db:
        assert db.query(Submission).count() == before


def test_csrf_required(client):
    r = client.post("/fr/formulaire/contact", data={"nom": "a", "prenom": "b", "email": "a@example.org", "sujet": "s", "message": "m", "consent": "on"})
    assert r.status_code == 400


def test_rate_limit(client):
    old = config.FORM_RATE_PER_HOUR
    config.FORM_RATE_PER_HOUR = 1
    c = TestClient(app, headers={"x-forwarded-for": "203.0.113.77"})
    data = {"email": "rl@example.org", "langue": "Français"}
    assert submit(c, "newsletter", data).status_code == 200
    assert submit(c, "newsletter", data).status_code == 429
    config.FORM_RATE_PER_HOUR = old


def test_xss_is_escaped(client):
    r = submit(client, "contact", {"nom": "<script>alert(1)</script>", "prenom": "X", "email": "x@example.org", "sujet": "s", "message": "m"})
    ref = re.search(r"ADS-CON-[\w-]+", r.text).group(0)
    adm = login("xss-admin@example.org", "president")
    with SessionLocal() as db:
        sid = db.scalar(select(Submission.id).where(Submission.reference == ref))
    html = adm.get(f"/admin/demandes/{sid}").text
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html
    from app.web import render_md
    assert "<script>" not in str(render_md("<script>x</script> [a](javascript:alert(1))"))


# ------------------------------------------------------------------ administration

def test_login_lockout_and_first_login_flow(client):
    make_user("lock@example.org", "secretaire")
    for _ in range(5):
        html = client.get("/admin/connexion").text
        client.post("/admin/connexion", data={"csrf": csrf_of(html), "email": "lock@example.org", "password": "mauvais"})
    html = client.get("/admin/connexion").text
    r = client.post("/admin/connexion", data={"csrf": csrf_of(html), "email": "lock@example.org", "password": PW})
    assert r.status_code == 401  # verrouillé malgré le bon mot de passe

    # Premier login : mot de passe provisoire → changement obligatoire → activation 2FA obligatoire
    with SessionLocal() as db:
        u = User(email="new@example.org", role="tresorier", password_hash=hash_password("Provisoire-123!"), must_change_password=True)
        db.add(u)
        db.commit()
    c = TestClient(app)
    html = c.get("/admin/connexion").text
    c.post("/admin/connexion", data={"csrf": csrf_of(html), "email": "new@example.org", "password": "Provisoire-123!"})
    r = c.get("/admin/", follow_redirects=False)
    assert r.headers["location"] == "/admin/mot-de-passe"
    html = c.get("/admin/mot-de-passe").text
    r = c.post("/admin/mot-de-passe", data={"csrf": csrf_of(html), "current": "Provisoire-123!", "new": "court", "confirm": "court"})
    assert "12 caractères" in r.text
    c.post("/admin/mot-de-passe", data={"csrf": csrf_of(html), "current": "Provisoire-123!", "new": PW, "confirm": PW})
    r = c.get("/admin/", follow_redirects=False)
    assert r.headers["location"] == "/admin/2fa/activer"
    html = c.get("/admin/2fa/activer").text
    with SessionLocal() as db:
        secret = db.scalar(select(User).where(User.email == "new@example.org")).totp_secret
    c.post("/admin/2fa/activer", data={"csrf": csrf_of(html), "code": pyotp.TOTP(secret).now()})
    assert c.get("/admin/", follow_redirects=False).status_code == 200


def test_member_volunteer_partner_material_project_task():
    adm = login("pres@example.org", "president")
    # Création d'un membre
    r = admin_post(adm, "/admin/m/membres/nouveau", {"nom": "Fictif", "prenom": "Membre", "email": "m@example.org", "pays": "France",
                                                     "type_adhesion": "membre actif", "statut": "validé", "cotisation_payee": "on"})
    assert r.status_code == 303
    # Bénévole : formulaire public puis conversion en fiche
    pub = TestClient(app)
    r = submit(pub, "benevolat", {"nom": "Bene", "prenom": "Vole", "email": "bv@example.org", "pays": "Éthiopie", "competences": "Logistique",
                                  "disponibilites": "Week-ends", "langues": "somali, français", "domaines[]": ["Solidarité humanitaire"]})
    ref = re.search(r"ADS-BEN-[\w-]+", r.text).group(0)
    with SessionLocal() as db:
        sid = db.scalar(select(Submission.id).where(Submission.reference == ref))
    r = admin_post(adm, f"/admin/demandes/{sid}", {"status": "traité", "convert": "on"})
    assert r.headers["location"].startswith("/admin/m/benevoles/")
    # Partenariat
    assert admin_post(adm, "/admin/m/partenaires/nouveau", {"organisation": "Fondation Fictive", "pays": "France", "type": "fondation", "statut": "piste"}).status_code == 303
    # Don de matériel
    r = submit(pub, "don_materiel", {"nom": "Don", "prenom": "Ateur", "email": "d@example.org", "type_materiel": "Fauteuil roulant",
                                     "description": "2 fauteuils pliants", "quantite": "2", "etat": "Bon état", "localisation": "Rennes, France"})
    assert "ADS-MAT-" in r.text
    assert admin_post(adm, "/admin/m/stocks/nouveau", {"article": "Fauteuil pliant", "categorie": "fauteuil roulant", "quantite": "2", "etat": "bon", "statut": "en stock"}).status_code == 303
    # Projet puis tâche assignée avec notification
    r = admin_post(adm, "/admin/m/projets/nouveau", {"titre": "Projet fictif", "programme": "AMIRA HOPE", "pays": "Somaliland",
                                                     "budget_previsionnel": "12500,50", "statut": "en préparation"})
    pid = int(r.headers["location"].rsplit("/", 1)[1])
    r = admin_post(adm, "/admin/m/taches/nouveau", {"titre": "Rédiger la note", "projet_id": str(pid), "assigne_a": "sec@example.org",
                                                    "echeance": "2027-01-15", "priorite": "haute", "statut": "à faire", "notify": "on"})
    assert r.status_code == 303
    with SessionLocal() as db:
        assert db.scalar(select(MODELS["projets"]).where(MODELS["projets"].id == pid)).budget_previsionnel == 12500.50
        assert db.scalar(select(Outbox).where(Outbox.to == "sec@example.org", Outbox.subject.contains("Rédiger la note")))
    # Validation côté serveur dans l'administration
    r = admin_post(adm, "/admin/m/projets/nouveau", {"titre": "", "statut": "inventé"})
    assert r.status_code == 422


def test_permissions_least_privilege():
    # Bénévole : ni membres, ni demandes
    b = login("benevole@example.org", "benevole")
    assert b.get("/admin/m/membres").status_code == 403
    assert b.get("/admin/demandes").status_code == 403
    assert b.get("/admin/m/taches").status_code == 200
    assert admin_post(b, "/admin/m/taches/nouveau", {"titre": "x"}).status_code == 403
    # Secrétaire : voit les demandes mais pas les confidentielles
    s = login("sec2@example.org", "secretaire")
    html = s.get("/admin/demandes").text
    assert "ADS-CON-" in html and "ADS-AID-" not in html
    with SessionLocal() as db:
        aid = db.scalar(select(Submission.id).where(Submission.form_type == "aide"))
    assert s.get(f"/admin/demandes/{aid}").status_code == 404
    # Trésorier : pas de bénéficiaires ; pas de gestion des utilisateurs
    t = login("treso@example.org", "tresorier")
    assert t.get("/admin/m/beneficiaires").status_code == 403
    assert t.get("/admin/utilisateurs").status_code == 403
    assert t.get("/admin/m/finances").status_code == 200
    # Auditeur : lecture et export, aucune modification
    a = login("audit@example.org", "auditeur")
    assert a.get("/admin/m/finances/export.csv").status_code == 200
    assert admin_post(a, "/admin/m/finances/nouveau", {"date_operation": "2026-12-01", "libelle": "x", "sens": "recette", "montant": "1"}).status_code == 403
    # Directeur ne peut pas créer de super-administrateur
    d = login("dir@example.org", "president")
    assert admin_post(d, "/admin/utilisateurs", {"email": "evil@example.org", "role": "super_admin"}).status_code == 400


def test_antenna_isolation():
    A, P = MODELS["antennes"], MODELS["projets"]
    with SessionLocal() as db:
        a1, a2 = db.scalars(select(A.id).order_by(A.id).limit(2)).all()
        db.add_all([P(titre="Projet antenne 1", antenne_id=a1), P(titre="Projet antenne 2", antenne_id=a2)])
        db.commit()
        p2 = db.scalar(select(P.id).where(P.titre == "Projet antenne 2"))
    r = login("resp@example.org", "resp_antenne", antenna_id=a1)
    html = r.get("/admin/m/projets").text
    assert "Projet antenne 1" in html and "Projet antenne 2" not in html
    assert r.get(f"/admin/m/projets/{p2}").status_code == 404
    # une création est forcée sur son antenne
    admin_post(r, "/admin/m/projets/nouveau", {"titre": "Créé par resp", "antenne_id": str(a2)})
    with SessionLocal() as db:
        assert db.scalar(select(P.antenne_id).where(P.titre == "Créé par resp")) == a1


def test_beneficiary_no_medical_and_api_exclusion():
    adm = login("pres3@example.org", "president")
    html = adm.get("/admin/m/beneficiaires/nouveau").text
    assert "aucune donnée médicale" in html.lower()
    # API
    c = TestClient(app)
    assert c.get("/api/v1/modules").status_code == 401
    admin_post(login("root@example.org", "super_admin"), "/admin/api", {"name": "NEXUS 17"})
    # le jeton n'est affiché qu'une fois : on le crée directement pour le test
    from app.models import ApiToken
    from app.security import hash_token
    with SessionLocal() as db:
        db.add(ApiToken(name="test", token_hash=hash_token("adsp_test")))
        db.commit()
    h = {"Authorization": "Bearer adsp_test"}
    mods = c.get("/api/v1/modules", headers=h).json()
    keys = {m["key"] for m in mods}
    assert "projets" in keys and "beneficiaires" not in keys and "membres" not in keys
    assert c.get("/api/v1/modules/beneficiaires", headers=h).status_code == 404
    assert c.get("/api/v1/modules/projets", headers=h).json()["total"] >= 1
    assert c.get("/api/v1/statistiques/demandes", headers=h).status_code == 200


def test_exports_csv_xlsx():
    adm = login("exp@example.org", "president")
    r = adm.get("/admin/m/projets/export.csv")
    assert r.status_code == 200 and "titre" in r.text.splitlines()[0]
    r = adm.get("/admin/m/projets/export.xlsx")
    ws = load_workbook(io.BytesIO(r.content)).active
    assert ws.cell(1, 2).value == "titre" and ws.max_row >= 2
    r = adm.get("/admin/demandes/export.xlsx")
    assert load_workbook(io.BytesIO(r.content)).active.max_row >= 2
    assert adm.get("/admin/rapports?fmt=xlsx").status_code == 200
    # import CSV
    html = adm.get("/admin/m/financeurs").text
    files = {"file": ("f.csv", "nom;type;pays\nFondation Test;fondation;France\nSans type;inventé;France\n".encode(), "text/csv")}
    adm.post("/admin/m/financeurs/import", data={"csrf": csrf_of(html)}, files=files)
    with SessionLocal() as db:
        assert db.scalar(select(MODELS["financeurs"]).where(MODELS["financeurs"].nom == "Fondation Test"))
        assert not db.scalar(select(MODELS["financeurs"]).where(MODELS["financeurs"].nom == "Sans type"))


def test_backup_restore_roundtrip():
    root = login("root2@example.org", "super_admin")
    data = root.get("/admin/sauvegarde/telecharger").content
    with SessionLocal() as db:
        n_before = db.query(Submission).count()
        db.query(Submission).delete()
        db.commit()
        assert db.query(Submission).count() == 0
    html = root.get("/admin/sauvegarde").text
    r = root.post("/admin/sauvegarde/restaurer", data={"csrf": csrf_of(html), "confirm": "RESTAURER"},
                  files={"file": ("s.json", data, "application/json")}, follow_redirects=False)
    assert r.headers["location"] == "/admin/connexion"
    with SessionLocal() as db:
        assert db.query(Submission).count() == n_before


def test_persistence_after_restart():
    with SessionLocal() as db:
        n = db.query(Submission).count()
    with TestClient(app) as c2:  # nouveau cycle de démarrage complet
        assert c2.get("/health").json()["status"] == "ok"
    with SessionLocal() as db:
        assert db.query(Submission).count() == n > 0


def test_retention_purge():
    from datetime import datetime, timedelta
    with SessionLocal() as db:
        db.add(Submission(reference="ADS-OLD-1", form_type="contact", data={}, retention_until=datetime.utcnow() - timedelta(days=1)))
        db.commit()
    adm = login("purge@example.org", "president")
    admin_post(adm, "/admin/retention", {})
    with SessionLocal() as db:
        assert not db.scalar(select(Submission).where(Submission.reference == "ADS-OLD-1"))


def test_audit_log_and_headers():
    adm = login("log@example.org", "president")
    html = adm.get("/admin/journal").text
    assert "connexion" in html and "creation" in html
    r = adm.get("/admin/")
    assert r.headers["cache-control"] == "no-store" and "frame-ancestors 'none'" in r.headers["content-security-policy"]


def test_translation_override_from_admin():
    root = login("tr@example.org", "president")
    html = root.get("/admin/traductions?lang=en").text
    root.post("/admin/traductions", data={"csrf": csrf_of(html), "lang": "en", "k::Faire un don": "Give now"})
    assert "Give now" in TestClient(app).get("/en/").text


def test_preview_password_protects_private_routes(monkeypatch):
    # The public presentation is intentionally open even while preview mode
    # protects administrative, member and form routes.
    monkeypatch.setattr(config, "PREVIEW_PASSWORD", "apercu")
    with TestClient(app) as c:
        for lang in config.LANGS:
            assert c.get(f"/{lang}/").status_code == 200
            assert c.get(f"/{lang}/statuts").status_code == 200
        assert c.get("/health").status_code == 200
        assert c.get("/sitemap.xml").status_code == 200
        for path in ("/admin/connexion", "/fr/espace", "/fr/espace/connexion", "/fr/formulaire/adhesion"):
            r = c.get(path, follow_redirects=False)
            assert r.status_code == 401, path
            assert r.headers["www-authenticate"].startswith("Basic ")
            assert c.get(path, auth=("x", "incorrect"), follow_redirects=False).status_code == 401, path
        assert c.post("/fr/formulaire/adhesion", data={}).status_code == 401
        assert c.get("/admin/connexion", auth=("x", "apercu")).status_code == 200
        assert c.get("/fr/formulaire/adhesion", auth=("x", "apercu")).status_code == 200


# ------------------------------------------------------------------ phase 3 : adhérents, finances, PWA, impact

def test_member_number_card_verification_and_contributions():
    adm = login("adh@example.org", "president")
    r = admin_post(adm, "/admin/m/membres/nouveau", {"nom": "Carte", "prenom": "Test", "email": "c@example.org", "type_adhesion": "membre actif",
                                                     "statut": "en attente de validation"})
    mid = int(r.headers["location"].rsplit("/", 1)[1])
    assert adm.get(f"/admin/membres/{mid}/carte").status_code == 400  # pas de carte avant validation
    admin_post(adm, f"/admin/m/membres/{mid}", {"nom": "Carte", "prenom": "Test", "statut": "validé", "type_adhesion": "membre actif",
                                                "numero_adherent": "PIRATE-1"})  # champ auto : ignoré
    M = MODELS["membres"]
    with SessionLocal() as db:
        m = db.get(M, mid)
        assert re.fullmatch(r"ADS-M-\d{4}-\d{4}", m.numero_adherent) and m.carte_token and m.valide_jusqu
        token, numero = m.carte_token, m.numero_adherent
    card = adm.get(f"/admin/membres/{mid}/carte").text
    assert numero in card and "<svg" in card
    assert "Attestation d" in adm.get(f"/admin/membres/{mid}/attestation").text
    pub = TestClient(app).get(f"/verif/{token}").text
    assert "Adhésion valide" in pub and numero in pub and "Carte" not in pub.split("<main")[1] and "c@example.org" not in pub
    assert "Carte inconnue" in TestClient(app).get("/verif/faux-jeton-inexistant-123").text
    # cotisation pour l'année suivante → validité prolongée
    from datetime import date
    nxt = date.today().year + 1
    admin_post(adm, f"/admin/membres/{mid}/cotisations", {"annee": str(nxt), "montant": "20", "devise": "EUR", "date_paiement": date.today().isoformat(), "mode": "virement"})
    with SessionLocal() as db:
        assert db.get(M, mid).valide_jusqu == date(nxt, 12, 31)
    assert "20.00 EUR" in adm.get(f"/admin/membres/{mid}/cotisations").text
    # un bénévole ne voit pas les cotisations
    assert login("bv2@example.org", "benevole").get(f"/admin/membres/{mid}/cotisations").status_code == 403


def test_multicurrency_and_double_validation():
    t = login("treso2@example.org", "tresorier")
    r = admin_post(t, "/admin/m/finances/nouveau", {"date_operation": "2026-12-10", "libelle": "Achat fauteuils Hargeisa", "sens": "dépense",
                                                    "devise": "USD", "montant_devise": "2000", "taux_change": "0,92", "date_change": "2026-12-10", "categorie": "achats"})
    fid = int(r.headers["location"].rsplit("/", 1)[1])
    F_ = MODELS["finances"]
    with SessionLocal() as db:
        f = db.get(F_, fid)
        assert float(f.montant) == 1840.00 and float(f.taux_change) == 0.92 and f.statut_validation == "à valider"
    # le saisissant ne peut pas valider sa propre opération
    admin_post(t, f"/admin/finances/{fid}/valider", {})
    with SessionLocal() as db:
        assert db.get(F_, fid).statut_validation == "à valider"
    # une autre personne habilitée valide
    p = login("pres-fin@example.org", "president")
    admin_post(p, f"/admin/finances/{fid}/valider", {})
    with SessionLocal() as db:
        f = db.get(F_, fid)
        assert f.statut_validation == "validé" and f.valide_par == "pres-fin@example.org"
    # petite opération en euros : sous le seuil, taux forcé à 1
    r = admin_post(t, "/admin/m/finances/nouveau", {"date_operation": "2026-12-11", "libelle": "Timbres", "sens": "dépense", "devise": "EUR",
                                                    "montant_devise": "12,50", "taux_change": "3"})
    with SessionLocal() as db:
        f = db.get(F_, int(r.headers["location"].rsplit("/", 1)[1]))
        assert float(f.montant) == 12.50 and float(f.taux_change) == 1 and f.statut_validation == "sous le seuil"
    # un coordinateur n'a pas accès aux finances
    assert login("coord@example.org", "coordinateur").get("/admin/m/finances").status_code == 403
    admin_post(t, "/admin/m/finances/nouveau", {"date_operation": "2026-12-12", "libelle": "Loyer", "sens": "dépense", "devise": "EUR", "montant_devise": "1500", "taux_change": "1"})
    assert "seconde validation" in p.get("/admin/").text  # alerte au tableau de bord


def test_pwa_and_offline_rules(client):
    m = client.get("/manifest.webmanifest")
    assert m.status_code == 200 and '"display": "standalone"' in m.text
    sw = client.get("/sw.js")
    assert sw.status_code == 200 and "admin|api|verif" in sw.text and "formulaire" in sw.text
    assert client.get("/static/img/icon-512.png").status_code == 200
    assert 'rel="manifest"' in client.get("/fr/").text
    assert client.get("/fr/hors-connexion").status_code == 200


def test_impact_page_aggregated_and_honest(client):
    html = client.get("/fr/impact").text
    assert "bénévoles actifs" in html and "non publié sous 5" in html  # moins de 5 bénéficiaires : non publié
    Bn = MODELS["beneficiaires"]
    with SessionLocal() as db:
        for i in range(5):
            db.add(Bn(code=f"BEN-TEST-{i}", statut="suivi"))
        db.commit()
    html = client.get("/fr/impact").text
    assert "non publié sous 5" not in html and "BEN-TEST" not in html


# ------------------------------------------------------------------ vie associative, dossiers, éthique

def _member(db, nom, statut="validé", type_="membre actif", until=None, email=None):
    from datetime import date
    M = MODELS["membres"]
    m = M(nom=nom, prenom="Test", statut=statut, type_adhesion=type_, email=email or f"{nom.lower()}@example.org",
          numero_adherent=f"ADS-M-2099-{nom[:4]}", carte_token=f"tok-{nom}-0123456789", valide_jusqu=until or date(2099, 12, 31))
    db.add(m)
    db.flush()
    return m.id


def test_general_assembly_rules():
    from datetime import date, datetime, timedelta
    from app.models import Assemblee, Resolution
    with SessionLocal() as db:
        ids = [_member(db, f"Votant{i}") for i in range(6)]
        hon = _member(db, "Honneur", type_="membre d'honneur")
        exp = _member(db, "Expire", until=date(2026, 1, 1))
        db.commit()
    s = login("secag@example.org", "secretaire")
    when = (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%dT18:00")
    r = admin_post(s, "/admin/assemblees", {"type": "AGE", "titre": "AGE test", "date_reunion": when, "lieu": "Rennes", "ordre_du_jour": "1. Modification des statuts"})
    aid = int(r.headers["location"].rsplit("/", 1)[1])
    html = s.get(f"/admin/assemblees/{aid}").text
    assert "Votant0" in html and "Honneur" not in html and "Expire" not in html  # droit de vote (art. 6 et 16)
    admin_post(s, f"/admin/assemblees/{aid}/convoquer", {})
    assert "moins de 15 jours" in s.get(f"/admin/assemblees/{aid}").text
    with SessionLocal() as db:
        assert db.scalar(select(Outbox).where(Outbox.to == "votant0@example.org", Outbox.subject.contains("Convocation")))
    # 3 procurations au même mandataire : refusé
    data = {f"mode_{ids[0]}": "présent"}
    for i in ids[1:4]:
        data[f"mode_{i}"], data[f"mand_{i}"] = "représenté", str(ids[0])
    admin_post(s, f"/admin/assemblees/{aid}/presences", data)
    assert "2 au maximum" in s.get(f"/admin/assemblees/{aid}").text
    # 4 présents + 2 représentés = 6 votants
    data = {f"mode_{i}": "présent" for i in ids[:4]}
    data.update({f"mode_{ids[4]}": "représenté", f"mand_{ids[4]}": str(ids[0]), f"mode_{ids[5]}": "représenté", f"mand_{ids[5]}": str(ids[1])})
    admin_post(s, f"/admin/assemblees/{aid}/presences", data)
    admin_post(s, f"/admin/assemblees/{aid}/resolutions", {"texte": "Modification de l'article 13", "majorite": "deux_tiers", "pour": "3", "contre": "3", "abstention": "0"})
    admin_post(s, f"/admin/assemblees/{aid}/resolutions", {"texte": "Modification bis", "majorite": "deux_tiers", "pour": "4", "contre": "2", "abstention": "0"})
    admin_post(s, f"/admin/assemblees/{aid}/resolutions", {"texte": "Approbation simple", "majorite": "simple", "pour": "3", "contre": "1", "abstention": "2"})
    admin_post(s, f"/admin/assemblees/{aid}/resolutions", {"texte": "Trop de voix", "majorite": "simple", "pour": "7", "contre": "0", "abstention": "0"})
    with SessionLocal() as db:
        res = db.scalars(select(Resolution).where(Resolution.assemblee_id == aid).order_by(Resolution.ordre)).all()
        # 3/6 < 2/3 rejetée ; 4/6 = 2/3 adoptée ; 3/6 pas > moitié → rejetée ; 4e refusée (7 > 6 votants)
        assert [r.resultat for r in res] == ["rejetée", "adoptée", "rejetée"]
    pv = s.get(f"/admin/assemblees/{aid}/pv").text
    assert "Projet de procès-verbal" in pv and "Résolution adoptée" in pv and "Test Votant4 par Test Votant0" in pv
    assert "ADS-M-2099" in s.get("/admin/registre-membres").text
    assert login("bv3@example.org", "benevole").get("/admin/assemblees").status_code == 403


def test_humanitarian_case_workflow():
    g = login("gest@example.org", "gestionnaire")
    r = admin_post(g, "/admin/m/dossiers/nouveau", {"beneficiaire_code": "BEN-0001", "public": "enfant", "gestionnaire": "gest@example.org",
                                                    "etape": "1 réception", "priorite": "haute", "programme": "Mère, Enfant et Handicap"})
    did = int(r.headers["location"].rsplit("/", 1)[1])
    D = MODELS["dossiers"]
    with SessionLocal() as db:
        assert re.fullmatch(r"ADS-D-\d{4}-\d{4}", db.get(D, did).numero)
    base = {"beneficiaire_code": "BEN-0001", "public": "enfant", "gestionnaire": "gest@example.org", "priorite": "haute"}
    # mise en œuvre interdite sans autorisation parentale pour un enfant
    assert admin_post(g, f"/admin/m/dossiers/{did}", {**base, "etape": "5 mise en œuvre"}).status_code == 422
    admin_post(g, f"/admin/m/dossiers/{did}", {**base, "etape": "5 mise en œuvre", "autorisation_parentale": "on", "autorisation_ref": "Classeur A"})
    admin_post(g, f"/admin/dossiers/{did}/evenement", {"type": "correspondance", "texte": "Courrier envoyé à l'hôpital partenaire"})
    # clôture interdite sans évaluation des résultats
    assert admin_post(g, f"/admin/m/dossiers/{did}", {**base, "etape": "7 clôturé", "autorisation_parentale": "on"}).status_code == 422
    admin_post(g, f"/admin/m/dossiers/{did}", {**base, "etape": "7 clôturé", "autorisation_parentale": "on", "resultats": "Orientation réalisée"})
    html = g.get(f"/admin/m/dossiers/{did}").text
    assert "1 réception → 5 mise en œuvre" in html and "Courrier envoyé" in html and "5 mise en œuvre → 7 clôturé" in html
    with SessionLocal() as db:
        assert db.get(D, did).date_cloture
    assert login("sec3@example.org", "secretaire").get("/admin/m/dossiers").status_code == 403
    assert login("treso3@example.org", "tresorier").get(f"/admin/m/dossiers/{did}").status_code == 403


def test_ethics_registers():
    p = login("pres-eth@example.org", "president")
    r = admin_post(p, "/admin/m/risques/nouveau", {"titre": "Détournement de dons en espèces", "categorie": "fraude", "probabilite": "3", "gravite": "4", "statut": "ouvert"})
    rid = int(r.headers["location"].rsplit("/", 1)[1])
    with SessionLocal() as db:
        assert db.get(MODELS["risques"], rid).criticite == 12
    assert admin_post(p, "/admin/m/risques/nouveau", {"titre": "x", "categorie": "fraude", "probabilite": "9", "gravite": "1"}).status_code == 422
    assert admin_post(p, "/admin/m/incidents/nouveau", {"date_incident": "2026-12-01", "type": "fraude", "description": "Test fictif"}).status_code == 303
    assert login("sec4@example.org", "secretaire").get("/admin/m/incidents").status_code == 403
    assert login("coord2@example.org", "coordinateur").get("/admin/m/conflits").status_code == 403
    a = login("aud2@example.org", "auditeur")
    assert a.get("/admin/m/incidents").status_code == 200
    assert admin_post(a, "/admin/m/incidents/nouveau", {"date_incident": "2026-12-01", "type": "fraude", "description": "x"}).status_code == 403


def test_obligations_calendar_and_hr_module():
    from datetime import date, timedelta
    s = login("sec-obl@example.org", "secretaire")
    soon = (date.today() + timedelta(days=10)).isoformat()
    late = (date.today() - timedelta(days=3)).isoformat()
    assert admin_post(s, "/admin/m/obligations/nouveau", {"intitule": "Assemblée générale annuelle (test)", "categorie": "statutaire",
                      "fondement": "Statuts art. 16", "concerne": "siège", "echeance": soon, "periodicite": "annuelle", "statut": "à faire"}).status_code == 303
    assert admin_post(s, "/admin/m/obligations/nouveau", {"intitule": "Déclaration de modification (test)", "categorie": "légale",
                      "concerne": "siège", "echeance": late, "statut": "à faire"}).status_code == 303
    dash = s.get("/admin/").text
    assert "Assemblée générale annuelle (test)" in dash and "en retard depuis le" in dash
    # RH : module sensible, fermé au secrétariat et aux bénévoles, ouvert à la direction, absent de l'API
    assert s.get("/admin/m/personnel").status_code == 403
    assert login("ben-rh@example.org", "benevole").get("/admin/m/personnel").status_code == 403
    d = login("dir-rh@example.org", "directeur")
    fin = (date.today() + timedelta(days=15)).isoformat()
    assert admin_post(d, "/admin/m/personnel/nouveau", {"nom": "Fictif", "prenom": "Test", "statut_rh": "service civique",
                      "poste": "Animation", "date_debut": "2026-12-01", "date_fin": fin, "etat": "en poste"}).status_code == 303
    assert "se terminant dans les 30 jours" in d.get("/admin/").text
    from app.api import API_EXCLUDED
    assert "personnel" in API_EXCLUDED


def test_interactive_map_on_antennas_page(client):
    html = client.get("/fr/antennes").text
    assert "/static/img/carte.svg" in html and "/static/img/carte-corne.svg" in html
    assert 'data-pin=' in html and "Borama" in html
    # aucune implantation présentée comme enregistrée sans justificatif
    assert "non justifié à ce jour" in html and ">justifié<" not in html
    assert client.get("/static/img/carte.svg").status_code == 200


def test_personal_spaces_invitation_login_and_isolation():
    import re as _re
    from datetime import date
    from app.models import PortalAccount
    sec = login("sec-esp@example.org", "secretaire")
    with SessionLocal() as db:
        M, B = MODELS["membres"], MODELS["benevoles"]
        m1 = M(nom="Fictif", prenom="Amina", email="amina.fictif@example.org", statut="validé", numero_adherent="ADS-M-2026-9001",
               carte_token="tok-esp-1", valide_jusqu=date(2099, 12, 31))
        m2 = M(nom="Autre", prenom="Personne", email="autre.fictif@example.org", statut="validé", numero_adherent="ADS-M-2026-9002")
        m3 = M(nom="Attente", prenom="Test", email="attente.fictif@example.org", statut="en attente de validation")
        b1 = B(nom="Benevole", prenom="Test", email="benevole.fictif@example.org", statut="actif")
        db.add_all([m1, m2, m3, b1]); db.commit()
        ids = m1.id, m3.id, b1.id
        T = MODELS["taches"]
        db.add(T(titre="Tâche visible du bénévole", assigne_a="benevole.fictif@example.org", statut="à faire"))
        db.add(T(titre="Tâche d'une autre personne", assigne_a="x@example.org", statut="à faire")); db.commit()
    # pas d'espace avant validation de l'adhésion
    admin_post(sec, "/admin/espaces", {"kind": "membres", "oid": str(ids[1])})
    assert "après validation" in sec.get("/admin/espaces").text
    # invitation d'un adhérent validé
    assert admin_post(sec, "/admin/espaces", {"kind": "membres", "oid": str(ids[0])}).status_code == 303
    page = sec.get("/admin/espaces").text
    tok = _re.search(r"/espace/activation/([\w-]+)", page).group(1)
    # les non habilités ne peuvent pas inviter
    assert login("tres-esp@example.org", "tresorier").get("/admin/espaces").status_code == 403
    # activation : mot de passe faible refusé, puis lien à usage unique
    c = TestClient(app, headers={"x-forwarded-for": "203.0.113.77"})
    act = c.get(f"/espace/activation/{tok}")
    assert act.status_code == 200 and "amina.fictif@example.org" in act.text
    assert c.post(f"/espace/activation/{tok}", data={"csrf": csrf_of(act.text), "password": "court", "password2": "court"}).status_code == 422
    r = c.post(f"/espace/activation/{tok}", data={"csrf": csrf_of(act.text), "password": "Espace-Fictif-2026", "password2": "Espace-Fictif-2026"}, follow_redirects=False)
    assert r.status_code == 303
    assert c.get(f"/espace/activation/{tok}").status_code == 410
    # connexion : erreur générique puis succès
    lp = c.get("/fr/espace/connexion").text
    assert c.post("/fr/espace/connexion", data={"csrf": csrf_of(lp), "email": "amina.fictif@example.org", "password": "faux"}).status_code == 401
    r = c.post("/fr/espace/connexion", data={"csrf": csrf_of(lp), "email": "amina.fictif@example.org", "password": "Espace-Fictif-2026"}, follow_redirects=False)
    assert r.status_code == 303
    home = c.get("/fr/espace").text
    assert "ADS-M-2026-9001" in home and "ADS-M-2026-9002" not in home and "Personne" not in home
    assert "ADS-M-2026-9001" in c.get("/fr/espace/carte").text
    # pas d'accès à l'administration avec un compte d'espace personnel
    assert c.get("/admin/", follow_redirects=False).status_code in (302, 303, 401, 403)
    # bénévole : ne voit que ses tâches
    admin_post(sec, "/admin/espaces", {"kind": "benevoles", "oid": str(ids[2])})
    tok2 = _re.search(r"/espace/activation/([\w-]+)", sec.get("/admin/espaces").text).group(1)
    c2 = TestClient(app, headers={"x-forwarded-for": "203.0.113.78"})
    a2 = c2.get(f"/espace/activation/{tok2}").text
    c2.post(f"/espace/activation/{tok2}", data={"csrf": csrf_of(a2), "password": "Benevole-Fictif-26", "password2": "Benevole-Fictif-26"})
    l2 = c2.get("/fr/espace/connexion").text
    c2.post("/fr/espace/connexion", data={"csrf": csrf_of(l2), "email": "benevole.fictif@example.org", "password": "Benevole-Fictif-26"})
    h2 = c2.get("/fr/espace").text
    assert "Tâche visible du bénévole" in h2 and "Tâche d'une autre personne" not in h2 and "Mon adhésion" not in h2
    # désactivation : l'accès est coupé immédiatement
    with SessionLocal() as db:
        acc_id = db.scalar(select(PortalAccount.id).where(PortalAccount.email == "benevole.fictif@example.org"))
    admin_post(sec, "/admin/espaces", {"toggle": str(acc_id)})
    assert c2.get("/fr/espace", follow_redirects=False).status_code == 303


def test_page_content_translated_with_notice(client):
    en = client.get("/en/missions").text
    assert "Our missions" in en and "French version prevails" in en and "Nos missions" not in en.split("<main")[1][:3000]
    ar = client.get("/ar/missions").text
    assert 'dir="rtl"' in ar and "مهامنا" in ar and "يُعتمد النص الفرنسي" in ar
    so = client.get("/so/faq").text
    assert "inta badan la is weydiiyo" in so and "Soomaali" in so
    # menus traduits
    assert ">Our missions<" in en or "Our missions</a>" in en
    # les statuts ne sont jamais traduits : version française avec avertissement
    st = client.get("/en/statuts").text
    assert "has not been translated yet" in st
    # interface des nouveautés traduite
    assert "Our work in France" in client.get("/en/").text
    assert "Member or volunteer space" in client.get("/en/espace/connexion").text


def test_customs_rules_and_column_migration():
    from sqlalchemy import create_engine, inspect as _insp, text as _text
    c = login("coord-dou@example.org", "coordinateur")
    base = {"reference": "EXP-TEST-1", "destination": "Borama", "statut": "en transit"}
    assert admin_post(c, "/admin/m/expeditions/nouveau", base).status_code == 422
    assert admin_post(c, "/admin/m/expeditions/nouveau", {**base, "documents_douane": "on"}).status_code == 422
    ok = {**base, "documents_douane": "on", "liste_colisage": "DRIVE/colisage-1", "facture_proforma": "DRIVE/proforma-1",
          "mode_transport": "maritime (conteneur)", "nb_colis": "12", "poids_kg": "850", "valeur_declaree_eur": "1200",
          "caractere_humanitaire": "on"}
    assert admin_post(c, "/admin/m/expeditions/nouveau", ok).status_code == 303
    assert admin_post(c, "/admin/m/expeditions/nouveau", {**ok, "reference": "EXP-TEST-2", "statut": "distribué"}).status_code == 422
    # migration : une ancienne table sans les nouvelles colonnes les reçoit au démarrage
    import app.seed as seed
    path = tempfile.mktemp(suffix=".db")
    eng = create_engine(f"sqlite:///{path}")
    with eng.begin() as conn:
        conn.execute(_text("CREATE TABLE e_expeditions (id INTEGER PRIMARY KEY, reference VARCHAR(255))"))
        conn.execute(_text("INSERT INTO e_expeditions (id, reference) VALUES (1, 'ANCIEN')"))
    old = seed.engine
    seed.engine = eng
    try:
        seed.add_missing_columns()
    finally:
        seed.engine = old
    cols = {x["name"] for x in _insp(eng).get_columns("e_expeditions")}
    assert {"poids_kg", "declaration_export", "valeur_declaree_eur"} <= cols
    with eng.connect() as conn:
        assert conn.execute(_text("SELECT reference FROM e_expeditions")).scalar() == "ANCIEN"


def test_surplus_watch_partners_and_accounting_export():
    from datetime import date, timedelta
    co = login("coord-circ@example.org", "coordinateur")
    hier = (date.today() - timedelta(days=1)).isoformat()
    base = {"donateur": "Boulangerie fictive", "type": "alimentaire", "statut": "redistribué", "quantite": "20", "unite": "kg"}
    assert admin_post(co, "/admin/m/collectes/nouveau", base).status_code == 422                       # date manquante
    assert admin_post(co, "/admin/m/collectes/nouveau", {**base, "date_limite": hier, "type_date": "DLC (à consommer jusqu'au)"}).status_code == 422
    assert admin_post(co, "/admin/m/collectes/nouveau", {**base, "date_limite": hier, "type_date": "DDM (de préférence avant)"}).status_code == 303
    demain = (date.today() + timedelta(days=1)).isoformat()
    admin_post(co, "/admin/m/collectes/nouveau", {**base, "statut": "collecté", "date_limite": demain, "type_date": "DLC (à consommer jusqu'au)"})
    assert "produits alimentaires à date limite" in co.get("/admin/").text
    # veille : doublon refusé, alerte de revérification
    ap = {"intitule": "Appel fictif santé", "financeur": "Fondation Exemple", "lien": "https://exemple.org/appel-1", "statut": "repéré"}
    assert admin_post(co, "/admin/m/subventions/nouveau", ap).status_code == 303
    assert admin_post(co, "/admin/m/subventions/nouveau", {**ap, "lien": ""}).status_code == 422
    assert admin_post(co, "/admin/m/subventions/nouveau", {**ap, "intitule": "Autre", "financeur": "Autre"}).status_code == 422
    assert "à (re)vérifier" in co.get("/admin/").text
    # partenaires : pas de convention sans vérifications
    pa = {"organisation": "Partenaire fictif", "statut": "convention signée"}
    assert admin_post(co, "/admin/m/partenaires/nouveau", pa).status_code == 422
    ok = {**pa, "verif_existence": "on", "verif_comptes": "on", "verif_sanctions": "on"}
    assert admin_post(co, "/admin/m/partenaires/nouveau", ok).status_code == 422
    assert admin_post(co, "/admin/m/partenaires/nouveau", {**ok, "convention_ref": "DRIVE/convention-1"}).status_code == 303
    # export comptable : réservé, opérations en attente exclues
    assert co.get("/admin/finances/export-comptable.csv").status_code == 403
    t = login("tres-cpt@example.org", "tresorier")
    y = date.today().year
    common = {"date_operation": f"{y}-03-01", "devise": "EUR", "taux_change": "1", "categorie": "dons"}
    admin_post(t, "/admin/m/finances/nouveau", {**common, "libelle": "Don fictif", "sens": "recette", "montant_devise": "50"})
    admin_post(t, "/admin/m/finances/nouveau", {**common, "libelle": "Gros achat fictif", "sens": "dépense", "montant_devise": "5000"})
    csv_txt = t.get(f"/admin/finances/export-comptable.csv?annee={y}").text
    assert "Don fictif" in csv_txt and "50,00" in csv_txt and "Gros achat fictif" not in csv_txt and "seconde validation" in csv_txt
