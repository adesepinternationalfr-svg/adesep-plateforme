# Rapport des tests

Exécution : 15 décembre 2026, Python 3.13, base SQLite temporaire, données exclusivement fictives. Commande : `pytest -q`.

**Résultat : 31 tests, 31 réussis, 0 échec** (mise à jour du 16/12/2026).

- ✅ test_all_pages_all_languages
- ✅ test_statuts_complete_and_identity_honest
- ✅ test_antennes_never_claimed_registered
- ✅ test_mobile_ready
- ✅ test_search_and_seo
- ✅ test_aid_request_fictive
- ✅ test_form_translated_ack_in_somali
- ✅ test_server_validation
- ✅ test_honeypot_and_speed_trap
- ✅ test_csrf_required
- ✅ test_rate_limit
- ✅ test_xss_is_escaped
- ✅ test_login_lockout_and_first_login_flow
- ✅ test_member_volunteer_partner_material_project_task
- ✅ test_permissions_least_privilege
- ✅ test_antenna_isolation
- ✅ test_beneficiary_no_medical_and_api_exclusion
- ✅ test_exports_csv_xlsx
- ✅ test_backup_restore_roundtrip
- ✅ test_persistence_after_restart
- ✅ test_retention_purge
- ✅ test_audit_log_and_headers
- ✅ test_translation_override_from_admin
- ✅ test_preview_password_protects_site

- ✅ test_member_number_card_verification_and_contributions
- ✅ test_multicurrency_and_double_validation
- ✅ test_pwa_and_offline_rules
- ✅ test_impact_page_aggregated_and_honest
- ✅ test_general_assembly_rules
- ✅ test_humanitarian_case_workflow
- ✅ test_ethics_registers

## Correspondance avec la section 20 du cahier des charges

| Exigence | Test |
|---|---|
| Création d'un membre | test_member_volunteer_partner_material_project_task |
| Inscription d'un bénévole (formulaire, puis fiche) | idem |
| Demande d'aide fictive | test_aid_request_fictive |
| Partenariat, don de matériel, projet, tâche assignée | test_member_volunteer_partner_material_project_task |
| Gestion des permissions | test_permissions_least_privilege, test_antenna_isolation |
| Notifications (boîte d'envoi, accusé multilingue) | test_aid_request_fictive, test_form_translated_ack_in_somali |
| Export Excel et CSV, import CSV | test_exports_csv_xlsx |
| Navigation multilingue, RTL | test_all_pages_all_languages, test_translation_override_from_admin |
| Affichage mobile | test_mobile_ready, plus captures d'écran à 390 px de large |
| Sauvegarde et restauration | test_backup_restore_roundtrip |
| Persistance après redémarrage | test_persistence_after_restart |
| Protection des formulaires (CSRF, anti-spam, limite, validation, XSS) | test_csrf_required, test_honeypot_and_speed_trap, test_rate_limit, test_server_validation, test_xss_is_escaped |
| Isolation des données confidentielles | test_permissions_least_privilege, test_beneficiary_no_medical_and_api_exclusion |
| Verrouillage, 2FA obligatoire, journal, en-têtes | test_login_lockout_and_first_login_flow, test_audit_log_and_headers |

## Contrôles visuels
Captures d'écran Chromium : accueil sur ordinateur (1280 px) et sur mobile (390 px), accueil en arabe (droite à gauche), formulaire d'aide, page des antennes. Défauts corrigés : débordement horizontal en arabe, en-tête sur deux lignes, contraste du sous-titre.

## Non testé à ce jour
Envoi SMTP réel (pas de messagerie configurée), PostgreSQL Supabase (seul SQLite a été testé ; le code SQLAlchemy est indépendant du moteur), workflows GitHub Actions, déploiement Render.

## Ajouts du 16/12/2026
Carte d'adhérent (capture vérifiée), page d'impact (capture vérifiée), validation à deux personnes, conversion de devises, règles hors connexion.

**Note technique :** ces ajouts modifient deux tables (membres, finances). Sur une base déjà en production, il faudra une migration ; aucune base de production n'existe encore.
