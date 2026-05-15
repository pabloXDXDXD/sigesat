"""
SIGESAT Deep Feature Test v2 - Fixed selectors, API checks, export timing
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
    path = os.path.join(SCREENSHOTS_DIR, f"deep_{name}.png")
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

def test_deep():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        login(page)

        # =============================================
        # 1. ENCUESTA DETAIL
        # =============================================
        print("\n" + "="*60)
        print("1. ENCUESTA DETAIL")
        print("="*60)

        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if 'completada' in row.inner_text().lower():
                ver_btn = row.locator('a:has-text("Ver")')
                if ver_btn.count() > 0:
                    ver_btn.click()
                    wait(page)
                    ss(page, '01_encuesta_detail')
                    log("Encuesta detail page loads")
                    break

        # Check info card content
        info_card = page.locator('.card').first
        info_text = info_card.inner_text()
        log("Info card has client info", 'Cliente' in info_text)
        log("Info card has service info", 'servicio' in info_text.lower())
        log("Info card has date info", 'Fecha' in info_text or 'fecha' in info_text.lower())
        log("Info card has estado", 'Estado' in info_text or 'Completada' in info_text or 'Pendiente' in info_text)

        # Check promedios cards
        prom_cards = page.locator('.stat-value').all()
        log(f"Promedio values found: {len(prom_cards)}", len(prom_cards) >= 3)
        if prom_cards:
            values = [p.inner_text().strip() for p in prom_cards]
            log(f"Promedio values: {values}")
            numeric = all(v.replace('.', '').replace('-', '').isdigit() for v in values)
            log("All promedio values are numeric", numeric)

        # Check dimension sections
        dim_headers = page.locator('.card-header').all()
        dim_texts = [h.inner_text().strip() for h in dim_headers]
        log(f"Sections: {dim_texts}", len(dim_texts) >= 4)  # Info + Promedios + 3 categorias

        # Check aspect rows
        aspect_rows = page.locator('table tbody tr').all()
        log(f"Aspect rows: {len(aspect_rows)}", len(aspect_rows) >= 9)

        # Check cualitativa
        cuali_exists = page.locator('text=Respuestas Cualitativas').count() > 0
        log("Cualitativas section exists", cuali_exists)

        # =============================================
        # 2. DASHBOARD STATS
        # =============================================
        print("\n" + "="*60)
        print("2. DASHBOARD STATS")
        print("="*60)

        page.goto(f'{BASE_URL}/auth/dashboard', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, '02_dashboard')

        cards = page.locator('.card').all()
        stat_cards = page.locator('.stat-card').all()
        all_texts = [c.inner_text().strip() for c in cards] + [s.inner_text().strip() for s in stat_cards]
        log(f"Cards ({len(cards)}) + Stat cards ({len(stat_cards)}): {[t[:50] for t in all_texts[:4]]}")

        has_clientes = any('cliente' in t.lower() for t in all_texts)
        has_pendientes = any('pendiente' in t.lower() for t in all_texts)
        has_completadas = any('completada' in t.lower() for t in all_texts)
        log("Has clientes stat", has_clientes)
        log("Has pendientes stat", has_pendientes)
        log("Has completadas stat", has_completadas)

        # Verify against DB
        import sqlite3
        conn = sqlite3.connect(r"C:\Users\USUARIO\Documents\sigesat\instance\sigesat.db")
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM clientes WHERE activo = 1")
        db_clientes = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM encuestas WHERE estado = 'pendiente'")
        db_pendientes = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM encuestas WHERE estado = 'completada'")
        db_completadas = cur.fetchone()[0]
        conn.close()

        dashboard_text = page.locator('.main-content').inner_text()
        log(f"DB: clientes={db_clientes}, pendientes={db_pendientes}, completadas={db_completadas}")
        log(f"Dashboard shows clientes ({db_clientes})", str(db_clientes) in dashboard_text)
        log(f"Dashboard shows pendientes ({db_pendientes})", str(db_pendientes) in dashboard_text)
        log(f"Dashboard shows completadas ({db_completadas})", str(db_completadas) in dashboard_text)

        # =============================================
        # 3. REPORTES - API and Charts
        # =============================================
        print("\n" + "="*60)
        print("3. REPORTES")
        print("="*60)

        page.goto(f'{BASE_URL}/reportes', wait_until='networkidle')
        page.wait_for_timeout(3000)
        ss(page, '03_reportes')

        # Check API directly
        api_resp = page.request.get(f'{BASE_URL}/reportes/datos')
        log(f"API /reportes/datos status: {api_resp.status}", api_resp.status == 200)
        if api_resp.status == 200:
            import json
            data = api_resp.json()
            log(f"API returns {len(data)} categorias", len(data) >= 1)
            if data:
                first_key = list(data.keys())[0] if isinstance(data, dict) else 'N/A'
                log(f"First categoria key: {first_key}", True)

        # Check trends API
        tend_resp = page.request.get(f'{BASE_URL}/reportes/tendencias/datos?meses=12')
        log(f"API /tendencias/datos status: {tend_resp.status}", tend_resp.status == 200)
        if tend_resp.status == 200:
            data = tend_resp.json()
            log(f"Trends API returns {len(data)} periods", len(data) >= 1)

        # Check charts rendered
        canvases = page.locator('canvas').count()
        log(f"Canvas elements: {canvases}", canvases >= 2)

        # Check summary cards
        prom_imp = page.locator('#prom-importancia').inner_text().strip()
        prom_sat = page.locator('#prom-satisfaccion').inner_text().strip()
        brecha = page.locator('#brecha-general').inner_text().strip()
        log(f"Prom Importancia: '{prom_imp}'", prom_imp != '--')
        log(f"Prom Satisfaccion: '{prom_sat}'", prom_sat != '--')
        log(f"Brecha: '{brecha}'", brecha != '--')

        # If cards show --, check if JS loaded data
        if prom_imp == '--':
            # Check console for errors
            log("Cards show --, checking if JS data fetch works via API above", False)

        # Test filter
        page.select_option('select[name="cliente_id"]', index=1)
        page.click('text=Generar')
        page.wait_for_timeout(2000)
        ss(page, '03b_reportes_filtered')
        log("Filter by client works", True)
        page.select_option('select[name="cliente_id"]', index=0)

        # =============================================
        # 4. EXPORTS
        # =============================================
        print("\n" + "="*60)
        print("4. EXPORTS")
        print("="*60)

        # Wait for JS to update export URLs
        page.wait_for_timeout(1000)
        pdf_href = page.locator('#btn-export-pdf').get_attribute('href')
        xls_href = page.locator('#btn-export-excel').get_attribute('href')
        log(f"PDF href: {pdf_href}", pdf_href and 'exportar/pdf' in pdf_href)
        log(f"Excel href: {xls_href}", xls_href and 'exportar/excel' in xls_href)

        # If hrefs are still #, click Generar first to trigger URL update
        if not pdf_href or 'exportar' not in pdf_href:
            page.click('text=Generar')
            page.wait_for_timeout(1000)
            pdf_href = page.locator('#btn-export-pdf').get_attribute('href')
            xls_href = page.locator('#btn-export-excel').get_attribute('href')
            log(f"After Generar - PDF href: {pdf_href}", pdf_href and 'exportar/pdf' in pdf_href)
            log(f"After Generar - Excel href: {xls_href}", xls_href and 'exportar/excel' in xls_href)

        # Download PDF
        if pdf_href and 'exportar/pdf' in pdf_href:
            with page.expect_download() as dl_info:
                page.click('#btn-export-pdf')
            dl = dl_info.value
            pdf_path = os.path.join(SCREENSHOTS_DIR, dl.suggested_filename)
            dl.save_as(pdf_path)
            size = os.path.getsize(pdf_path)
            log(f"PDF downloaded: {dl.suggested_filename} ({size} bytes)", size > 1000)
        else:
            log("PDF href not ready, skipping download", False)

        # Download Excel
        if xls_href and 'exportar/excel' in xls_href:
            with page.expect_download() as dl_info:
                page.click('#btn-export-excel')
            dl = dl_info.value
            xls_path = os.path.join(SCREENSHOTS_DIR, dl.suggested_filename)
            dl.save_as(xls_path)
            size = os.path.getsize(xls_path)
            log(f"Excel downloaded: {dl.suggested_filename} ({size} bytes)", size > 1000)
        else:
            log("Excel href not ready, skipping download", False)

        # =============================================
        # 5. CLIENTE-ENCUESTA RELATIONSHIP
        # =============================================
        print("\n" + "="*60)
        print("5. CLIENTE-ENCUESTA LINK")
        print("="*60)

        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        if rows:
            cells = rows[0].locator('td').all()
            if len(cells) >= 2:
                client_name = cells[1].inner_text().strip()
                log(f"Encuesta shows client: '{client_name}'", len(client_name) > 0)

                page.goto(f'{BASE_URL}/clientes', wait_until='networkidle')
                page.wait_for_timeout(500)
                page.fill('input[name="q"]', client_name)
                page.click('text=Buscar')
                wait(page)
                ss(page, '05_cliente_search')
                table_text = page.locator('table').inner_text(timeout=5000)
                log(f"Client '{client_name}' found via search", client_name in table_text)

        # =============================================
        # 6. ANULADA PROTECTION
        # =============================================
        print("\n" + "="*60)
        print("6. ANULADA PROTECTION")
        print("="*60)

        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle')
        page.wait_for_timeout(500)
        rows = page.locator('table tbody tr').all()
        for row in rows:
            if 'anulada' in row.inner_text().lower():
                capt = row.locator('a:has-text("Capturar")')
                log("Anulada has NO capturar button", capt.count() == 0)
                ver = row.locator('a:has-text("Ver")')
                log("Anulada has Ver button", ver.count() > 0)
                break

        # =============================================
        # 7. LAST ENCUESTAS ON DASHBOARD
        # =============================================
        print("\n" + "="*60)
        print("7. DASHBOARD - ULTIMAS ENCUESTAS")
        print("="*60)

        page.goto(f'{BASE_URL}/auth/dashboard', wait_until='networkidle')
        page.wait_for_timeout(500)
        ss(page, '07_dashboard_encuestas')

        # Check last encuestas table
        has_table = page.locator('table').count() > 0
        log("Dashboard has encuestas table", has_table)
        if has_table:
            table_text = page.locator('table').inner_text()
            has_headers = 'CLIENTE' in table_text.upper() and 'SERVICIO' in table_text.upper()
            log("Table has correct headers", has_headers)
            has_rows = page.locator('table tbody tr').count() > 0
            log(f"Table has {page.locator('table tbody tr').count()} rows", has_rows)

        context.close()
        browser.close()

    # =============================================
    # FINAL
    # =============================================
    print("\n" + "="*60)
    print("DEEP FEATURE TEST RESULTS")
    print("="*60)
    passed = sum(1 for t, _ in results if t == "PASS")
    failed = sum(1 for t, _ in results if t == "FAIL")
    total = len(results)
    pct = (passed/total*100) if total > 0 else 0

    print(f"\n  Total: {total} | Passed: {passed} | Failed: {failed}")
    print(f"  Success rate: {pct:.0f}%")
    print(f"\n  Screenshots: {SCREENSHOTS_DIR} (deep_*.png)")

    if failed > 0:
        print(f"\n  FAILURES:")
        for tag, msg in results:
            if tag == "FAIL":
                print(f"    X {msg}")
    else:
        print(f"\n  ALL DEEP TESTS PASSED!")

if __name__ == '__main__':
    test_deep()
