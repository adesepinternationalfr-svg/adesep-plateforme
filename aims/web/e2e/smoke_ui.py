"""Test de bout en bout de l'interface (Playwright + Chrome headless).

Les appels réseau vers Supabase sont interceptés et servis à partir de fixtures (données fictives de démo) :
on vérifie que chaque écran privé s'affiche sans erreur sur téléphone et sur ordinateur.
La sécurité (RLS, circuits) est testée séparément dans la base : supabase/tests/rls_tests.sql.
Usage : npm run build && npx vite preview --port 4173 &  puis  python3 e2e/smoke_ui.py
"""
import base64, json, re, sys, time, pathlib
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
FX = json.loads((HERE / 'fixtures.json').read_text())
BASE = 'http://localhost:4173'
UID = FX['profiles'][0]['id']

def b64(d): return base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
JWT = b64({'alg': 'HS256', 'typ': 'JWT'}) + '.' + b64({'sub': UID, 'role': 'authenticated', 'aal': 'aal1', 'amr': [{'method': 'password', 'timestamp': int(time.time())}],
                                                     'exp': int(time.time()) + 3600, 'email': 'ui.test@example.invalid'}) + '.sig'
USER = {'id': UID, 'aud': 'authenticated', 'role': 'authenticated', 'email': 'ui.test@example.invalid', 'factors': [], 'app_metadata': {}, 'user_metadata': {}}
SESSION = {'access_token': JWT, 'refresh_token': 'fake', 'expires_in': 3600, 'expires_at': int(time.time()) + 3600, 'token_type': 'bearer', 'user': USER}

def handle(route):
    req = route.request
    u = urlparse(req.url)
    if '/auth/v1/' in u.path:
        if u.path.endswith('/user'): return route.fulfill(json=USER)
        if u.path.endswith('/logout'): return route.fulfill(status=204, body='')
        return route.fulfill(json={})
    if '/rest/v1/rpc/' in u.path:
        fn = u.path.rsplit('/', 1)[1]
        return route.fulfill(json=FX.get(fn) or {'branches': 6, 'projects_active': 0, 'beneficiaries': None, 'distributions_done': 0})
    table = u.path.rsplit('/', 1)[1]
    rows = FX.get(table, [])
    q = parse_qs(u.query)
    for k, v in q.items():          # filtres simples eq.
        if k in ('select', 'order', 'limit', 'or') : continue
        m = re.match(r'eq\.(.*)', v[0])
        if m: rows = [r for r in rows if str(r.get(k)) == m.group(1)]
    if req.method != 'GET' and req.method != 'HEAD':
        return route.fulfill(json=[rows[0]] if rows else [{}])
    headers = {'content-range': f'0-{max(len(rows)-1,0)}/{len(rows)}', 'access-control-expose-headers': 'content-range'}
    if 'vnd.pgrst.object' in (req.headers.get('accept') or ''):
        return route.fulfill(json=rows[0] if rows else None, headers=headers)
    return route.fulfill(json=rows, headers=headers)

ROUTES = ['/app', '/app/kanban', '/app/forms', '/app/branches', '/app/departments', '/app/calendar', '/app/reports', '/app/map',
          '/app/search?q=Demo', '/app/notifications', '/app/audit', '/app/profile', '/app/admin']
MODS = ['projects', 'tasks', 'milestones', 'meetings', 'decisions', 'documents', 'households', 'beneficiaries', 'consents', 'distributions',
        'distribution-items', 'employees', 'volunteers', 'budgets', 'budget-lines', 'expenses', 'transactions', 'donations', 'grants', 'partners',
        'grant-applications', 'agreements', 'suppliers', 'purchase-requests', 'purchase-orders', 'warehouses', 'inventory', 'stock-movements',
        'medical-cases', 'medical-referrals', 'appointments', 'incidents', 'complaints', 'indicator-results', 'branches', 'programs', 'indicators']
tpl = FX['form_templates'][0]['id']; sub = FX['form_submissions'][0]['id']
ROUTES += ['/app/m/' + m for m in MODS] + [f'/app/forms/{tpl}/new', f'/app/forms/{tpl}/blank', f'/app/forms/sub/{sub}']

results, shots = [], HERE / 'screens'
shots.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    for label, vp in [('mobile', {'width': 390, 'height': 844}), ('ordinateur', {'width': 1366, 'height': 900})]:
        ctx = browser.new_context(viewport=vp, is_mobile=label == 'mobile', service_workers='block')
        ctx.route(re.compile(r'.*supabase\.co/.*'), handle)
        ctx.route(re.compile(r'.*tile\.openstreetmap\.org/.*'), lambda r: r.fulfill(status=204, body=''))
        ctx.add_init_script(f"localStorage.setItem('sb-kwqqavvlmqrzanwgeqtp-auth-token', {json.dumps(json.dumps(SESSION))})")
        page = ctx.new_page()
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        for r in ROUTES:
            errs.clear()
            page.goto(BASE + '/#' + r)
            page.wait_for_timeout(700)
            body = page.inner_text('body')
            ok = not errs and 'Chargement…' not in body[:200] and len(body) > 50
            if r in ('/app', '/app/m/expenses', '/app/forms', f'/app/forms/{tpl}/new', '/app/kanban') :
                page.screenshot(path=str(shots / f"{label}_{r.strip('/').replace('/', '_') or 'home'}.png")[:200], full_page=False)
            results.append((label, r, 'OK' if ok else 'ÉCHEC', '; '.join(errs)[:200]))
        # interaction : ouvrir le formulaire de création d'une dépense
        page.goto(BASE + '/#/app/m/expenses'); page.wait_for_timeout(600)
        page.get_by_role('button', name=re.compile('Nouveau')).first.click(); page.wait_for_timeout(400)
        results.append((label, 'création dépense (formulaire)', 'OK' if page.get_by_text('Taux vers EUR').count() else 'ÉCHEC', ''))
        ctx.close()
    browser.close()

fails = [r for r in results if r[2] != 'OK']
for r in results: print(' | '.join(r))
print(f"\n{len(results) - len(fails)}/{len(results)} écrans OK")
sys.exit(1 if fails else 0)
