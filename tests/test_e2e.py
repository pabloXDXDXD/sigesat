"""
SIGESAT End-to-End Browser Test
Uses system Chrome/Edge via Playwright channel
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
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {msg}")

def screenshot(page, name):
    path = os.path.join(SCREENSHOTS_DIR, f"{name}.png")
    page.screenshot(path=path, full_page=True)
    print(f"    Screenshot: {name}.png")

def test_all():
    with sync_playwright() as p:
        # Try Chrome first, then Edge
        browser = None
        for channel in ['chrome', 'msedge', 'chromium']:
            try:
                browser = p.chromium.launch(channel=channel, headless=True)
                print(f"Using browser channel: {channel}")
                break
            except Exception as e:
                print(f"  {channel} not available: {e}")
        
        if not browser:
            print("ERROR: No browser found. Install Chrome or Edge.")
            sys.exit(1)

        context = browser.new_context(viewport={'width': 1280, 'height': 900})
        page = context.new_page()
        
        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
        page.on("pageerror", lambda err: console_logs.append(f"[ERROR] {err}"))

        # ===== 1. LOGIN =====
        print("\n=== 1. LOGIN ===")
        page.goto(f'{BASE_URL}/auth/login', wait_until='networkidle')
        screenshot(page, '01_login_page')
        log("Login page loads")
        
        page.fill('input[name="username"]', USERNAME)
        page.fill('input[name="password"]', PASSWORD)
        page.click('button[type="submit"]')
        page.wait_for_load_state('networkidle', timeout=15000)
        screenshot(page, '03_after_login')
        
        current_url = page.url
        print(f"    URL after login: {current_url}")
        
        if '/dashboard' in current_url:
            log("Login SUCCESS - redirected to dashboard")
            logged_in = True
        else:
            log(f"Login FAILED - still at {current_url}", False)
            # Check for flash messages
            alerts = page.locator('.alert').all()
            for a in alerts:
                txt = a.inner_text()
                if txt:
                    log(f"  Alert: {txt}")
            logged_in = False

        if not logged_in:
            # Debug: check CSRF
            csrf = page.locator('input[name="csrf_token"]')
            if csrf.count() > 0:
                log("CSRF token exists in form")
            else:
                log("CSRF token MISSING", False)
            # Print console errors
            for cl in console_logs[-5:]:
                print(f"    Console: {cl}")
            browser.close()
            print_results()
            return

        # ===== 2. DASHBOARD =====
        print("\n=== 2. DASHBOARD ===")
        screenshot(page, '04_dashboard')
        heading = page.locator('h1, h2, h3').first.inner_text()
        log(f"Dashboard heading: {heading}")
        cards = page.locator('.card').count()
        log(f"Dashboard cards: {cards}")

        # ===== 3. CLIENTES =====
        print("\n=== 3. CLIENTES ===")
        page.goto(f'{BASE_URL}/clientes', wait_until='networkidle', timeout=15000)
        screenshot(page, '05_clientes')
        log("Clientes page loads")
        if page.locator('table').count() > 0:
            log("Clientes table exists")
        else:
            log("No clientes table", False)

        # ===== 4. ENCUESTAS =====
        print("\n=== 4. ENCUESTAS ===")
        page.goto(f'{BASE_URL}/encuestas', wait_until='networkidle', timeout=15000)
        screenshot(page, '06_encuestas')
        log("Encuestas page loads")

        # ===== 5. CAPTURA =====
        print("\n=== 5. CAPTURA ===")
        page.goto(f'{BASE_URL}/captura', wait_until='networkidle', timeout=15000)
        screenshot(page, '07_captura')
        log("Captura page loads")

        # ===== 6. REPORTES =====
        print("\n=== 6. REPORTES ===")
        page.goto(f'{BASE_URL}/reportes', wait_until='networkidle', timeout=15000)
        screenshot(page, '08_reportes')
        log("Reportes page loads")
        if page.locator('canvas').count() > 0:
            log("Charts found")
        else:
            log("No charts (may need data)")

        screenshot(page, '09_final')
        browser.close()
    
    print_results()

def print_results():
    print("\n" + "="*60)
    print("TEST RESULTS")
    print("="*60)
    passed = sum(1 for t, _ in results if t == "PASS")
    failed = sum(1 for t, _ in results if t == "FAIL")
    print(f"Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    for tag, msg in results:
        icon = "PASS" if tag == "PASS" else "FAIL"
        print(f"  [{icon}] {msg}")
    if failed > 0:
        print(f"\nScreenshots: {SCREENSHOTS_DIR}")

if __name__ == '__main__':
    test_all()
