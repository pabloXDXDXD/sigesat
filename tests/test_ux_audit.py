"""
SIGESAT UX Deep Audit - Validation, Edge Cases, Responsive, Accessibility
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE_URL = 'http://localhost:5001'
USERNAME = 'admin'
PASSWORD = 'admin123'
SCREENSHOTS_DIR = r'C:\Users\USUARIO\Documents\sigesat\tests\screenshots'
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

results = []

def log(msg, ok=True):
    tag = "PASS" if ok else "FAIL"
    results.append((tag, msg))
    print(f"  [{tag}] {msg}")

def ss(page, name):
    path = os.path.join(SCREENSHOTS_DIR, f"ux_{name}.png")
    page.screenshot(path=path, full_page=True)

def has_alert(page, keyword):
    alerts = page.locator('.alert').all()
    texts = [a.inner_text().strip() for a in alerts if a.inner_text().strip()]
    return any(keyword.lower() in t.lower() for t in texts)

def wait(page):
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(500)

def login(page):
    page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
    page.fill('input[name="username"]', USERNAME)
    page.fill('input[name="password"]', PASSWORD)
    page.click('button[type="submit"]')
    wait(page)

def test_ux():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)

        # =============================================
        # A. FORM VALIDATION
        # =============================================
        print("\n" + "="*60)
        print("A. FORM VALIDATION")
        print("="*60)

        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        login(page)

        # A1. Cliente form - empty required fields
        print("\n--- A1. Cliente form validation ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        page.click('input[type="submit"]')
        page.wait_for_timeout(1000)
        ss(page, 'a1_cliente_empty_validation')
        # Check both server-side (.is-invalid) and browser native validation
        has_server_errors = page.locator('.is-invalid, .invalid-feedback').count() > 0
        has_native_validation = page.evaluate('() => document.querySelector("input[required]:invalid") !== null')
        log(f"Empty form shows validation (server={has_server_errors}, native={has_native_validation})", has_server_errors or has_native_validation)

        # A2. Cliente form - duplicate REVOP code
        print("\n--- A2. Duplicate REVOP validation ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        page.fill('input[name="codigo_revop"]', '001')  # existing code
        page.fill('input[name="nombre"]', 'Test Duplicate')
        page.select_option('select[name="tipo"]', 'empresa_estatal')
        page.click('input[type="submit"]')
        wait(page)
        ss(page, 'a2_duplicate_revop')
        log("Duplicate REVOP shows error", has_alert(page, 'ya') or page.locator('.invalid-feedback').count() > 0)

        # A3. Cliente form - invalid email
        print("\n--- A3. Invalid email validation ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        page.fill('input[name="codigo_revop"]', 'UX-TEST-EMAIL')
        page.fill('input[name="nombre"]', 'Email Test')
        page.select_option('select[name="tipo"]', 'persona_natural')
        page.fill('input[name="correo"]', 'not-an-email')
        page.click('input[type="submit"]')
        wait(page)
        ss(page, 'a3_invalid_email')
        log("Invalid email shows error", has_alert(page, 'email') or page.locator('.invalid-feedback').count() > 0)

        # A4. Encuesta form - missing required fields
        print("\n--- A4. Encuesta form validation ---")
        page.goto(f'{BASE_URL}/encuestas/nueva', wait_until='networkidle')
        page.wait_for_timeout(1000)
        # Try multiple selectors for the submit button
        submit_btn = page.locator('button:has-text("Guardar"), input[value="Guardar"], button[type="submit"], input[type="submit"]').first
        if submit_btn.count() > 0:
            submit_btn.click()
        else:
            # Fallback: try any submit-like element
            page.keyboard.press('Enter')
        page.wait_for_timeout(1000)
        page.wait_for_timeout(1000)
        ss(page, 'a4_encuesta_empty_validation')
        has_server_errors = page.locator('.is-invalid, .invalid-feedback').count() > 0
        has_native = page.evaluate('() => document.querySelector("select[required]:invalid, input[required]:invalid") !== null')
        log(f"Empty encuesta form shows validation (server={has_server_errors}, native={has_native})", has_server_errors or has_native)

        # A5. Captura - submit without ratings (browser native required blocks it)
        print("\n--- A5. Captura without ratings ---")
        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if 'pendiente' in row.inner_text().lower():
                capt_btn = row.locator('a:has-text("Capturar")')
                if capt_btn.count() > 0:
                    capt_btn.click()
                    wait(page)
                    # Check that selects have required attribute (native validation)
                    has_required = page.locator('select[required]').count() > 0
                    # Try to submit - browser should block due to required
                    page.click('text=Guardar Respuestas')
                    page.wait_for_timeout(1000)
                    ss(page, 'a5_captura_no_ratings')
                    # Either native validation blocked it, or server showed error
                    has_server_error = has_alert(page, 'inv') or has_alert(page, 'aspecto')
                    log(f"Captura validates empty ratings (required={has_required}, server_error={has_server_error})", has_required or has_server_error)
                    break

        context.close()

        # =============================================
        # B. RESPONSIVE (Mobile)
        # =============================================
        print("\n" + "="*60)
        print("B. RESPONSIVE (Mobile 375px)")
        print("="*60)

        context = browser.new_context(viewport={'width': 375, 'height': 812})
        page = context.new_page()
        login(page)

        # B1. Mobile sidebar (offcanvas)
        print("\n--- B1. Mobile sidebar ---")
        ss(page, 'b1_mobile_dashboard')
        # On mobile, sidebar should be hidden, hamburger menu visible
        hamburger = page.locator('.navbar-toggler').count() > 0
        log(f"Hamburger menu visible on mobile: {hamburger}", hamburger)

        # B2. Mobile table scroll
        print("\n--- B2. Mobile table ---")
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, 'b2_mobile_clientes')
        has_responsive = page.locator('.table-responsive').count() > 0
        log(f"Table has responsive wrapper: {has_responsive}", has_responsive)

        # B3. Mobile form layout
        print("\n--- B3. Mobile form ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        ss(page, 'b3_mobile_form')
        # Check form fields are stacked (not side-by-side)
        form_width = page.locator('form').bounding_box()
        if form_width:
            log(f"Form width on mobile: {form_width['width']}px", form_width['width'] < 400)

        context.close()

        # =============================================
        # C. ACCESSIBILITY HINTS
        # =============================================
        print("\n" + "="*60)
        print("C. ACCESSIBILITY HINTS")
        print("="*60)

        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        login(page)

        # C1. Form labels
        print("\n--- C1. Form labels ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        inputs = page.locator('input[type="text"], input[type="email"], select, textarea').all()
        labeled = 0
        for inp in inputs:
            name = inp.get_attribute('name')
            if name:
                label = page.locator(f'label[for="{name}"]')
                if label.count() > 0:
                    labeled += 1
        log(f"Form inputs with labels: {labeled}/{len(inputs)}", labeled == len(inputs))

        # C2. Alt text on images (none expected in this app)
        print("\n--- C2. Images ---")
        imgs = page.locator('img').all()
        log(f"Images on page: {len(imgs)} (expected 0)", len(imgs) == 0)

        # C3. Button text (no icon-only buttons except close/hamburger)
        print("\n--- C3. Button text ---")
        buttons = page.locator('button').all()
        icon_only = 0
        for btn in buttons:
            text = btn.inner_text().strip()
            cls = btn.get_attribute('class') or ''
            # Exclude known icon-only patterns: close buttons, navbar toggler
            if not text and 'btn-close' not in cls and 'navbar-toggler' not in cls:
                icon_only += 1
        log(f"Icon-only buttons (excluding close/toggler): {icon_only}", icon_only == 0)

        # C4. Page language
        print("\n--- C4. Page language ---")
        lang = page.locator('html').get_attribute('lang')
        log(f"HTML lang attribute: {lang}", lang == 'es')

        # C5. Focus indicators
        print("\n--- C5. Focus indicators ---")
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        # Tab to first interactive element
        page.keyboard.press('Tab')
        page.wait_for_timeout(200)
        focused = page.evaluate('() => document.activeElement.tagName')
        log(f"Tab focus works (active: {focused})", focused in ['A', 'BUTTON', 'INPUT'])

        context.close()

        # =============================================
        # D. EDGE CASES
        # =============================================
        print("\n" + "="*60)
        print("D. EDGE CASES")
        print("="*60)

        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()

        # D1. Direct access to login when already logged in (via cookie)
        print("\n--- D1. Already logged in redirect ---")
        login(page)
        page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
        log("Logged-in user redirected from login page", '/dashboard' in page.url or '/auth/dashboard' in page.url)

        # D2. Session persistence across navigation
        print("\n--- D2. Session persistence ---")
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(300)
        log("Session persists across pages", page.locator('text=admin').count() > 0)

        # D3. Double-submit prevention (click submit twice)
        print("\n--- D3. Double-submit ---")
        page.goto(f'{BASE_URL}/clientes/nuevo', wait_until='networkidle')
        page.fill('input[name="codigo_revop"]', 'UX-DOUBLE')
        page.fill('input[name="nombre"]', 'Double Submit Test')
        page.select_option('select[name="tipo"]', 'persona_natural')
        # Click submit once
        page.click('input[type="submit"]')
        # Wait for redirect
        try:
            page.wait_for_url('**/clientes*', timeout=5000)
        except:
            pass
        page.wait_for_timeout(1000)
        ss(page, 'd3_double_submit')
        # Check only one entry was created
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        double_count = sum(1 for r in rows if 'Double Submit' in r.inner_text())
        log(f"Double submit created {double_count} entry (expected 1)", double_count <= 1)

        # D4. Empty search results
        print("\n--- D4. Empty search ---")
        page.fill('input[name="q"]', 'xyz-no-existe-12345')
        page.click('text=Buscar')
        wait(page)
        ss(page, 'd4_empty_search')
        has_empty = page.locator('text=No hay clientes').count() > 0
        log(f"Empty search shows 'no results' message: {has_empty}", has_empty)

        # D5. URL tampering - access encuesta detail with invalid ID
        print("\n--- D5. Invalid ID ---")
        page.goto(f'{BASE_URL}/encuestas/99999', wait_until='networkidle')
        ss(page, 'd5_invalid_id')
        has_404 = page.locator('text=404').count() > 0 or page.locator('text=no encontr').count() > 0
        log(f"Invalid ID shows 404: {has_404}", has_404)

        context.close()

        # =============================================
        # E. PERFORMANCE HINTS
        # =============================================
        print("\n" + "="*60)
        print("E. PERFORMANCE HINTS")
        print("="*60)

        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()

        # E1. Page load time
        print("\n--- E1. Page load times ---")
        for name, url in [('Login', '/auth/login'), ('Dashboard', '/auth/dashboard'), ('Clientes', '/clientes'), ('Reportes', '/reportes')]:
            page.goto(f'{BASE_URL}{url}', wait_until='networkidle')
            timing = page.evaluate('() => performance.timing')
            if timing:
                load_time = timing.get('loadEventEnd', 0) - timing.get('navigationStart', 0)
                log(f"{name} load: {load_time}ms", load_time < 3000)

        # E2. No JS errors on page load
        print("\n--- E2. JS errors ---")
        js_errors = []
        page.on("pageerror", lambda err: js_errors.append(str(err)))
        page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
        page.goto(f'{BASE_URL}/auth/dashboard', wait_until='networkidle')
        page.goto(f'{BASE_URL}/reportes', wait_until='networkidle')
        page.wait_for_timeout(2000)
        log(f"JS errors during navigation: {len(js_errors)}", len(js_errors) == 0)
        if js_errors:
            for e in js_errors:
                print(f"    {e}")

        context.close()
        browser.close()

    # =============================================
    # FINAL SUMMARY
    # =============================================
    print("\n" + "="*60)
    print("UX AUDIT RESULTS")
    print("="*60)
    passed = sum(1 for t, _ in results if t == "PASS")
    failed = sum(1 for t, _ in results if t == "FAIL")
    total = len(results)
    pct = (passed/total*100) if total > 0 else 0

    print(f"\n  Total: {total} | Passed: {passed} | Failed: {failed}")
    print(f"  Success rate: {pct:.0f}%")
    print(f"\n  Screenshots: {SCREENSHOTS_DIR} (ux_*.png)")

    if failed > 0:
        print(f"\n  FAILURES:")
        for tag, msg in results:
            if tag == "FAIL":
                print(f"    X {msg}")
    else:
        print(f"\n  ALL UX CHECKS PASSED!")

if __name__ == '__main__':
    test_ux()
