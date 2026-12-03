import json
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
CONFIG_DIR = BASE_DIR / "config"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

APP_URL = "https://voice.coddlesuite.com/login"
AUTH_STATE_PATH = CONFIG_DIR / "auth_state.json"

def crawl_module(page, url, module_name):
    print(f"\n[*] Crawling module: {module_name} ({url})")
    try:
        page.goto(url, wait_until="networkidle", timeout=30000)
    except Exception as e:
        print(f"[!] Warning navigating to {url}: {e}")

    page.wait_for_timeout(2000)
    
    # Screenshot
    safe_name = "".join(c if c.isalnum() else "_" for c in module_name)
    screenshot_file = REPORTS_DIR / f"module_{safe_name}.png"
    page.screenshot(path=str(screenshot_file), full_page=True)
    print(f"    Saved screenshot: {screenshot_file.name}")
    
    # Links
    links = page.eval_on_selector_all("a", """elements => elements.map(e => ({
        text: e.innerText.trim(),
        href: e.href,
        ariaLabel: e.getAttribute('aria-label') || ''
    }))""")
    
    # Buttons
    buttons = page.eval_on_selector_all("button", """elements => elements.map(e => ({
        text: e.innerText.trim(),
        type: e.type,
        id: e.id,
        className: e.className,
        disabled: e.disabled
    }))""")
    
    # Inputs
    inputs = page.eval_on_selector_all("input, select, textarea", """elements => elements.map(e => ({
        tag: e.tagName.toLowerCase(),
        type: e.type,
        name: e.name,
        id: e.id,
        placeholder: e.placeholder,
        required: e.required
    }))""")
    
    # Tables
    tables = page.eval_on_selector_all("table", """elements => elements.map(e => ({
        headers: Array.from(e.querySelectorAll('th')).map(th => th.innerText.trim()),
        rowCount: e.querySelectorAll('tr').length
    }))""")
    
    # Tabs
    tabs = page.eval_on_selector_all("[role='tab']", """elements => elements.map(e => e.innerText.trim())""")
    
    return {
        "name": module_name,
        "url": page.url,
        "title": page.title(),
        "screenshot": str(screenshot_file.name),
        "links": [l for l in links if l['text'] or l['href']],
        "buttons": [b for b in buttons if b['text'] or b['id']],
        "inputs": inputs,
        "tables": tables,
        "tabs": tabs
    }

def main():
    print("=" * 65)
    print(" PHASE 1: CODDLE VOICE INTERACTIVE BROWSER & MODULE CRAWLER")
    print("=" * 65)
    
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(
                channel="chrome",
                headless=False,
                slow_mo=100
            )
            print("[+] Launched Google Chrome")
        except Exception:
            browser = p.chromium.launch(headless=False, slow_mo=100)
            print("[+] Launched Chromium")

        context_kwargs = {"viewport": {"width": 1440, "height": 900}}
        if AUTH_STATE_PATH.exists():
            print(f"[+] Found existing session: {AUTH_STATE_PATH}")
            context_kwargs["storage_state"] = str(AUTH_STATE_PATH)

        context = browser.new_context(**context_kwargs)
        page = context.new_page()

        print(f"[*] Navigating to {APP_URL}...")
        page.goto(APP_URL, wait_until="networkidle")
        page.wait_for_timeout(2000)

        # Check login status
        if "/login" in page.url or "/signup" in page.url:
            print("\n" + "=" * 60)
            print(">>> PLEASE LOG IN MANUALLY IN THE OPEN BROWSER WINDOW <<<")
            print("Enter your credentials, complete 2FA if prompted, and click Log in.")
            print("=" * 60)
            
            input("\n--> Once you have logged in and see the dashboard, press ENTER here to continue... ")

            # Wait a few seconds for dashboard to settle
            page.wait_for_timeout(3000)
            print(f"\n[+] Authenticated! Current URL: {page.url}")
            
            # Save auth session
            context.storage_state(path=str(AUTH_STATE_PATH))
            print(f"[+] Saved authentication state to: {AUTH_STATE_PATH}")

        # Discover navigation
        print("\n[*] Discovering main navigation, sidebar links, and modules...")
        nav_elements = page.eval_on_selector_all("nav a, aside a, header a, [role='navigation'] a, a", """elements => elements.map(e => ({
            text: e.innerText.trim(),
            href: e.href,
            ariaLabel: e.getAttribute('aria-label') || ''
        }))""")
        
        internal_links = {}
        for item in nav_elements:
            href = item['href']
            text = item['text'] or item['ariaLabel'] or (href.split('/')[-1] if href else "")
            if href.startswith("https://voice.coddlesuite.com") and not href.endswith(("#", "/logout", "/login", "/signup")):
                if href not in internal_links and text:
                    internal_links[href] = text

        print(f"[+] Discovered {len(internal_links)} accessible routes:\n")
        for h, t in internal_links.items():
            print(f"    - [{t}] -> {h}")

        modules_inventory = []
        
        # Crawl landing / home dashboard
        home_mod = crawl_module(page, page.url, "Dashboard_Home")
        modules_inventory.append(home_mod)

        # Crawl each discovered module
        for href, name in internal_links.items():
            if href != page.url:
                mod_data = crawl_module(page, href, name)
                modules_inventory.append(mod_data)

        # Save complete inventory
        inventory_file = REPORTS_DIR / "phase1_complete_inventory.json"
        with open(inventory_file, "w", encoding="utf-8") as f:
            json.dump(modules_inventory, f, indent=2)
            
        print("\n" + "=" * 65)
        print(f"[SUCCESS] PHASE 1 INVENTORY COMPLETE!")
        print(f"Report saved to: {inventory_file}")
        print("=" * 65)
        
        browser.close()

if __name__ == "__main__":
    main()
