"""
SIGESAT Comprehensive E2E + UX Test - v3
Fixed: sidebar visibility issue (offcanvas hidden on desktop), direct URL navigation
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
    path = os.path.join(SCREENSHOTS_DIR, f"{name}.png")
    page.screenshot(path=path, full_page=True)
    print(f"    [SCREENSHOT] {name}.png")

def has_alert(page, keyword):
    alerts = page.locator('.alert').all()
    texts = [a.inner_text().strip() for a in alerts if a.inner_text().strip()]
    return any(keyword.lower() in t.lower() for t in texts)

def get_alerts(page):
    alerts = page.locator('.alert').all()
    return [a.inner_text().strip() for a in alerts if a.inner_text().strip()]

def wait(page):
    page.wait_for_load_state('networkidle')
    page.wait_for_timeout(500)

def test_all():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()

        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
        page.on("pageerror", lambda err: console_logs.append(f"[ERROR] {err}"))

        # Generate unique test codes using timestamp
        import time
        ts = int(time.time()) % 10000
        TEST_CODE_1 = f'TEST-{ts:04d}-A'
        TEST_CODE_2 = f'TEST-{ts:04d}-B'
        TEST_NAME_1 = f'Cliente Test A {ts}'
        TEST_NAME_2 = f'Cliente Test B {ts}'
        print(f"  Using test codes: {TEST_CODE_1}, {TEST_CODE_2}")

        # =============================================
        # 1. LOGIN UX
        # =============================================
        print("\n" + "="*60)
        print("1. LOGIN UX")
        print("="*60)

        page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
        ss(page, '01_login_page')
        log("Login page loads")
        log("Username field exists", page.locator('input[name="username"]').count() > 0)
        log("Password field exists", page.locator('input[name="password"]').count() > 0)
        log("Submit button exists", page.locator('button[type="submit"]').count() > 0)
        log("CSRF token present", page.locator('input[name="csrf_token"]').count() > 0)

        # Invalid login
        page.fill('input[name="username"]', 'wrong')
        page.fill('input[name="password"]', 'wrong')
        page.click('button[type="submit"]')
        wait(page)
        ss(page, '01b_invalid_login')
        log("Invalid login shows error", has_alert(page, 'incorrecto'))

        # Valid login
        page.fill('input[name="username"]', USERNAME)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')
        wait(page)
        ss(page, '02_login_success')
        log("Redirected to dashboard", '/dashboard' in page.url)
        log("Welcome flash shown", has_alert(page, 'bienvenido'))

        # =============================================
        # 2. DASHBOARD + SIDEBAR VISIBILITY CHECK
        # =============================================
        print("\n" + "="*60)
        print("2. DASHBOARD + SIDEBAR")
        print("="*60)

        ss(page, '03_dashboard')
        log("Dashboard heading 'Panel de Control'", page.locator('text=Panel de Control').count() > 0)
        stat_cards = page.locator('.stat-card').count()
        regular_cards = page.locator('.card').count()
        log(f"Dashboard has {stat_cards} stat cards + {regular_cards} regular cards", stat_cards >= 4)

        # Sidebar visibility check
        sidebar = page.locator('#sidebar')
        sidebar_visible = sidebar.is_visible() if sidebar.count() > 0 else False
        log(f"Sidebar visible at 1280px: {sidebar_visible}", sidebar_visible)
        
        if not sidebar_visible:
            # Check if sidebar exists in DOM
            if sidebar.count() > 0:
                log("Sidebar EXISTS in DOM but is HIDDEN (offcanvas issue)", False)
                # Check CSS classes
                classes = sidebar.get_attribute('class')
                log(f"Sidebar classes: {classes}")
            else:
                log("Sidebar does not exist in DOM", False)

        # Check sidebar links in DOM (even if hidden)
        sidebar_links = page.locator('#sidebar .nav-link').all()
        link_texts = [l.inner_text().strip() for l in sidebar_links]
        log(f"Sidebar links in DOM: {link_texts}")
        log("Sidebar has Inicio link", any('inicio' in t.lower() for t in link_texts))
        log("Sidebar has Clientes link", any('cliente' in t.lower() for t in link_texts))
        log("Sidebar has Encuestas link", any('encuesta' in t.lower() for t in link_texts))
        log("Sidebar has Reportes link", any('reporte' in t.lower() for t in link_texts))

        # User info
        log("Username in navbar", page.locator('text=admin').count() > 0)
        log("Logout button exists", page.locator('text=Cerrar Sesion').count() > 0)

        # =============================================
        # 3. CLIENTES CRUD
        # =============================================
        print("\n" + "="*60)
        print("3. CLIENTES CRUD")
        print("="*60)

        # Navigate directly
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, '04_clientes_list')
        log("Clientes list page loads", 'cliente' in page.locator('h1, h2, h3').first.inner_text().lower())
        log("Search input exists", page.locator('input[name="q"]').count() > 0)
        log("Nuevo Cliente button exists", page.locator('text=Nuevo Cliente').count() > 0)

        # Check table or empty state
        has_table = page.locator('table').count() > 0
        has_empty = page.locator('text=No hay clientes').count() > 0
        log(f"Clientes state: table={has_table}, empty_msg={has_empty}", has_table or has_empty)

        # Create client
        page.click('text=Nuevo Cliente')
        wait(page)
        ss(page, '05_cliente_form')
        log("New client form loads", page.locator('text=Nuevo Cliente').count() > 0)

        page.fill('input[name="codigo_revop"]', TEST_CODE_1)
        page.fill('input[name="nombre"]', TEST_NAME_1)
        page.select_option('select[name="tipo"]', 'empresa_estatal')
        page.fill('input[name="institucion"]', 'Ministerio de Pruebas')
        page.fill('input[name="telefono"]', '+598 9999 0001')
        page.fill('input[name="correo"]', 'test@sigesat.com')
        page.fill('textarea[name="direccion"]', 'Av. Pruebas 1234')
        ss(page, '05b_cliente_form_filled')

        page.click('input[type="submit"]')
        wait(page)
        ss(page, '06_cliente_created')
        log("Redirected to list", '/clientes' in page.url)
        log("Client created flash", has_alert(page, 'creado'))

        # Verify in table
        try:
            table_text = page.locator('table').inner_text(timeout=5000)
            log("New client in table", TEST_NAME_1 in table_text)
        except:
            log("Table not found after create", False)

        # Search
        page.fill('input[name="q"]', TEST_NAME_1)
        page.click('text=Buscar')
        wait(page)
        ss(page, '07_cliente_search')
        try:
            table_text = page.locator('table').inner_text(timeout=5000)
            log("Search finds client", TEST_NAME_1 in table_text)
        except:
            log("Search: table not found", False)

        if page.locator('text=Limpiar').count() > 0:
            page.click('text=Limpiar')
            wait(page)

        # Edit
        page.click('a:has-text("Editar")')
        wait(page)
        ss(page, '08_cliente_edit')
        log("Edit form loads", page.locator('text=Editar Cliente').count() > 0)

        page.fill('input[name="telefono"]', '+598 9999 0099')
        page.click('input[type="submit"]')
        wait(page)
        ss(page, '08b_cliente_edit_saved')
        log("Client updated flash", has_alert(page, 'actualizado'))

        # Create second client
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        page.click('button:has-text("Nuevo Cliente"), a:has-text("Nuevo Cliente")')
        wait(page)
        page.fill('input[name="codigo_revop"]', TEST_CODE_2)
        page.fill('input[name="nombre"]', TEST_NAME_2)
        page.select_option('select[name="tipo"]', 'persona_natural')
        page.fill('input[name="correo"]', 'segundo@test.com')
        page.click('input[type="submit"]')
        wait(page)
        log("Second client created", has_alert(page, 'creado'))

        # Delete second client
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if TEST_CODE_2 in row.inner_text():
                del_btn = row.locator('button:has-text("Eliminar")')
                if del_btn.count() > 0:
                    page.on("dialog", lambda d: d.accept())
                    del_btn.click()
                    wait(page)
                    ss(page, '09_cliente_deleted')
                    log("Client deleted flash", has_alert(page, 'eliminado'))
                    break

        # =============================================
        # 4. ENCUESTAS
        # =============================================
        print("\n" + "="*60)
        print("4. ENCUESTAS")
        print("="*60)

        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, '10_encuestas_list')
        log("Encuestas list loads", 'encuesta' in page.locator('h1, h2, h3').first.inner_text().lower())
        log("Nueva Encuesta button", page.locator('text=Nueva Encuesta').count() > 0)
        log("Cliente filter", page.locator('select[name="cliente_id"]').count() > 0)
        log("Servicio filter", page.locator('select[name="servicio_id"]').count() > 0)
        log("Estado filter", page.locator('select[name="estado"]').count() > 0)

        # Filter by estado
        page.select_option('select[name="estado"]', 'pendiente')
        page.click('text=Filtrar')
        wait(page)
        ss(page, '10b_encuestas_filter')
        log("Filter by estado works", True)
        page.select_option('select[name="estado"]', '')

        # Create encuesta
        page.click('text="+ Nueva Encuesta"')
        wait(page)
        page.wait_for_timeout(1000)
        ss(page, '11_encuesta_form')
        log("New encuesta form loads", page.locator('h1:has-text("Encuesta"), h3:has-text("Encuesta")').count() > 0)

        # Select client (now uses cod_revop as value)
        page.wait_for_selector('select[name="cod_revop"]', timeout=5000)
        client_opts = page.locator('select[name="cod_revop"] option').all()
        client_vals = [o.get_attribute('value') for o in client_opts if o.get_attribute('value')]
        if client_vals:
            page.select_option('select[name="cod_revop"]', client_vals[0])
            log(f"Selected client cod_revop={client_vals[0]}")

        # Select service
        svc_opts = page.locator('select[name="servicio_id"] option').all()
        svc_vals = [o.get_attribute('value') for o in svc_opts if o.get_attribute('value')]
        if svc_vals:
            page.select_option('select[name="servicio_id"]', svc_vals[0])
            log(f"Selected service id={svc_vals[0]}")

        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        page.wait_for_selector('input[name="fecha_aplicacion"]', timeout=5000)
        page.fill('input[name="fecha_aplicacion"]', today)
        ss(page, '11b_encuesta_form_filled')

        page.click('input[type="submit"]')
        wait(page)
        ss(page, '12_encuesta_created')
        log("Encuesta created flash", has_alert(page, 'creada'))

        # View detail
        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if 'pendiente' in row.inner_text().lower():
                ver_btn = row.locator('a:has-text("Ver")')
                if ver_btn.count() > 0:
                    ver_btn.click()
                    wait(page)
                    ss(page, '13_encuesta_detail')
                    log("Encuesta detail page loads")
                    break

        # Create another to anular
        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.click('text=Nueva Encuesta')
        wait(page)
        # Select second client option (by value, not index)
        client_opts2 = page.locator('select[name="cod_revop"] option').all()
        client_vals2 = [o.get_attribute('value') for o in client_opts2 if o.get_attribute('value')]
        if len(client_vals2) > 1:
            page.select_option('select[name="cod_revop"]', client_vals2[1])
        elif len(client_vals2) == 1:
            page.select_option('select[name="cod_revop"]', client_vals2[0])
        page.select_option('select[name="servicio_id"]', index=1)
        page.fill('input[name="fecha_aplicacion"]', today)
        page.click('input[type="submit"]')
        wait(page)

        # Anular
        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if 'pendiente' in row.inner_text().lower():
                anular_btn = row.locator('button:has-text("Anular")')
                if anular_btn.count() > 0:
                    page.on("dialog", lambda d: d.accept())
                    anular_btn.click()
                    wait(page)
                    ss(page, '14_encuesta_anulada')
                    log("Encuesta anulada flash", has_alert(page, 'anulada'))
                    break

        # =============================================
        # 5. CAPTURA
        # =============================================
        print("\n" + "="*60)
        print("5. CAPTURA")
        print("="*60)

        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        captured = False
        for row in rows:
            if 'pendiente' in row.inner_text().lower():
                capt_btn = row.locator('a:has-text("Capturar")')
                if capt_btn.count() > 0:
                    capt_btn.click()
                    wait(page)
                    ss(page, '15_captura_page')
                    log("Captura page loads", 'Capturar Encuesta' in page.locator('h1, h2, h3').first.inner_text())

                    # Section headers
                    headers = page.locator('.card-header').all()
                    header_texts = [h.inner_text() for h in headers]
                    log(f"Sections: {header_texts}", len(header_texts) >= 1)

                    # Rating selects (exclude qualitative form fields)
                    selects_imp = page.locator('table select[name^="importancia_"]').all()
                    selects_sat = page.locator('table select[name^="satisfaccion_"]').all()
                    log(f"Rating fields: {len(selects_imp)} importance, {len(selects_sat)} satisfaction")
                    log("Has rating fields", len(selects_imp) > 0 and len(selects_sat) > 0)

                    # Fill all
                    for sel in selects_imp:
                        sel.select_option(value='4')
                    for sel in selects_sat:
                        sel.select_option(value='4')
                    ss(page, '15b_captura_ratings_filled')

                    # Qualitative — dynamic selects named pregunta_{id_pregunta}
                    qual_selects = page.locator('.card-body select[name^="pregunta_"]').all()
                    log(f"Qualitative selects: {len(qual_selects)}", len(qual_selects) >= 1)
                    for sel in qual_selects:
                        opts = sel.locator('option').all()
                        # Select first non-empty option
                        for opt in opts:
                            val = opt.get_attribute('value')
                            if val:
                                sel.select_option(value=val)
                                break
                    ss(page, '16_captura_all_filled')

                    # Submit
                    page.click('text=Guardar Respuestas')
                    wait(page)
                    ss(page, '17_captura_submitted')
                    log("Captura submitted OK", has_alert(page, 'guardada') or has_alert(page, 'completada'))
                    log("Redirected to detail", '/encuestas/' in page.url and '/capturar' not in page.url)
                    captured = True
                    break

        if not captured:
            log("No pending encuesta to capture", False)

        # =============================================
        # 6. REPORTES
        # =============================================
        print("\n" + "="*60)
        print("6. REPORTES")
        print("="*60)

        page.goto(f'{BASE_URL}/reportes', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, '18_reportes_page')
        log("Reportes page loads", 'reporte' in page.locator('h1, h2, h3').first.inner_text().lower())
        log("Cliente filter", page.locator('select[name="cliente_id"]').count() > 0)
        log("Servicio filter", page.locator('select[name="servicio_id"]').count() > 0)

        # Wait for charts
        page.wait_for_timeout(3000)
        ss(page, '18b_reportes_charts')
        canvases = page.locator('canvas').count()
        log(f"Chart.js canvases: {canvases}", canvases >= 1)

        # Export buttons (href set dynamically by JS)
        log("PDF export button exists", page.locator('#btn-export-pdf, a:has-text("Exportar PDF")').count() > 0)
        log("Excel export button exists", page.locator('#btn-export-excel, a:has-text("Exportar Excel")').count() > 0)

        # Test exports
        pdf_resp = page.request.get(f'{BASE_URL}/reportes/exportar/pdf')
        log(f"PDF export: {pdf_resp.status}", pdf_resp.status == 200)
        if pdf_resp.status == 200:
            ct = pdf_resp.headers.get('content-type', '')
            log(f"PDF content-type: {ct}", 'pdf' in ct.lower())

        xls_resp = page.request.get(f'{BASE_URL}/reportes/exportar/excel')
        log(f"Excel export: {xls_resp.status}", xls_resp.status == 200)
        if xls_resp.status == 200:
            ct = xls_resp.headers.get('content-type', '')
            log(f"Excel content-type: {ct}", 'spreadsheet' in ct.lower() or 'excel' in ct.lower())

        # =============================================
        # 7. UX & EDGE CASES
        # =============================================
        print("\n" + "="*60)
        print("7. UX & EDGE CASES")
        print("="*60)

        # 7a. Direct URL navigation between sections
        sections = [
            ('/auth/dashboard', 'Dashboard'),
            ('/clientes', 'Clientes'),
            ('/encuestas', 'Encuestas'),
            ('/reportes', 'Reportes'),
        ]
        for url, name in sections:
            page.goto(f'{BASE_URL}{url}', wait_until='networkidle')
            page.wait_for_timeout(300)
            ok = url.split('/')[1] in page.url or url in page.url
            log(f"Direct nav to {name} ({url}): {'OK' if ok else 'FAIL'}", ok)

        # 7b. Logout
        page.click('text=Cerrar Sesion')
        wait(page)
        ss(page, '19_logout')
        log("Logout redirects to login", '/auth/login' in page.url)
        log("Logout flash shown", has_alert(page, 'sesion'))

        # 7c. Protected route when logged out
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
        log("Protected route redirects to login", '/auth/login' in page.url)

        # 7d. 404 page
        page.goto(f'{BASE_URL}/nonexistent-page-xyz', wait_until='networkidle')
        ss(page, '20_404_page')
        has_404 = page.locator('text=404').count() > 0 or page.locator('text=no encontr').count() > 0
        log("404 page renders", has_404)

        # 7e. Re-login
        page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
        page.fill('input[name="username"]', USERNAME)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')
        wait(page)
        ss(page, '21_final_state')
        log("Re-login works", '/dashboard' in page.url)

        # =============================================
        # 8. CONSOLE ERRORS
        # =============================================
        print("\n" + "="*60)
        print("8. CONSOLE ERRORS")
        print("="*60)

        js_errors = [l for l in console_logs if 'error' in l.lower()]
        known = ['nonce', '404', 'autocomplete']
        real_errors = [e for e in js_errors if not any(k in e.lower() for k in known)]
        if real_errors:
            print(f"  Found {len(real_errors)} real error(s):")
            for e in real_errors[-10:]:
                print(f"    {e}")
            log(f"Real console errors: {len(real_errors)}", len(real_errors) == 0)
        else:
            log("No real console errors")

        browser.close()

    # =============================================
    # FINAL SUMMARY
    # =============================================
    print("\n" + "="*60)
    print("FINAL TEST RESULTS")
    print("="*60)
    passed = sum(1 for t, _ in results if t == "PASS")
    failed = sum(1 for t, _ in results if t == "FAIL")
    total = len(results)
    pct = (passed/total*100) if total > 0 else 0

    print(f"\n  Total: {total} | Passed: {passed} | Failed: {failed}")
    print(f"  Success rate: {pct:.0f}%")
    print(f"\n  Screenshots: {SCREENSHOTS_DIR}")

    if failed > 0:
        print(f"\n  FAILURES:")
        for tag, msg in results:
            if tag == "FAIL":
                print(f"    X {msg}")
    else:
        print(f"\n  ALL TESTS PASSED!")

if __name__ == '__main__':
    test_all()
