import asyncio
import json
import os
import sys
from pathlib import Path
from playwright.async_api import async_playwright

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

APP_URL = "https://voice.coddlesuite.com/"

async def explore_phase1():
    print(f"[*] Starting Phase 1 Exploration on {APP_URL}")
    async with async_playwright() as p:
        # Launch browser (prefer system chrome if available, or chromium)
        try:
            browser = await p.chromium.launch(
                headless=False,
                channel="chrome"
            )
            print("[+] Launched Google Chrome (headful mode)")
        except Exception as e:
            print(f"[!] System Chrome launch failed ({e}), falling back to bundled chromium...")
            browser = await p.chromium.launch(headless=False)

        context = await browser.new_context(
            viewport={"width": 1440, "height": 900},
            record_video_dir=str(REPORTS_DIR / "videos")
        )
        page = await context.new_page()

        console_logs = []
        page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))

        print(f"[*] Navigating to {APP_URL}...")
        try:
            response = await page.goto(APP_URL, wait_until="networkidle", timeout=60000)
            status_code = response.status if response else "Unknown"
            print(f"[+] Navigation complete. HTTP Status: {status_code}")
        except Exception as e:
            print(f"[!] Navigation timeout or error: {e}. Capturing current state...")

        await page.wait_for_timeout(3000)
        current_url = page.url
        title = await page.title()
        print(f"[+] Current Page URL: {current_url}")
        print(f"[+] Page Title: {title}")

        # Capture Screenshot
        screenshot_path = REPORTS_DIR / "phase1_login_page.png"
        await page.screenshot(path=str(screenshot_path), full_page=True)
        print(f"[+] Screenshot saved to: {screenshot_path}")

        # Capture DOM HTML
        dom_html = await page.content()
        dom_path = REPORTS_DIR / "phase1_login_dom.html"
        dom_path.write_text(dom_html, encoding="utf-8")
        print(f"[+] Full DOM HTML saved to: {dom_path}")

        # Capture Accessibility Snapshot
        try:
            a11y_snapshot = await page.accessibility.snapshot()
            a11y_path = REPORTS_DIR / "phase1_login_a11y.json"
            a11y_path.write_text(json.dumps(a11y_snapshot, indent=2), encoding="utf-8")
            print(f"[+] Accessibility snapshot saved to: {a11y_path}")
        except Exception as e:
            print(f"[!] Accessibility snapshot error: {e}")

        # Inspect all input fields, buttons, links, forms
        inputs = await page.locator("input, select, textarea").all()
        print(f"\n--- Discovered Inputs ({len(inputs)}) ---")
        input_details = []
        for idx, el in enumerate(inputs):
            tag = await el.evaluate("e => e.tagName.toLowerCase()")
            inp_type = await el.get_attribute("type") or "text"
            inp_name = await el.get_attribute("name") or ""
            inp_id = await el.get_attribute("id") or ""
            inp_placeholder = await el.get_attribute("placeholder") or ""
            is_visible = await el.is_visible()
            info = {
                "index": idx,
                "tag": tag,
                "type": inp_type,
                "name": inp_name,
                "id": inp_id,
                "placeholder": inp_placeholder,
                "visible": is_visible
            }
            input_details.append(info)
            print(f"  [{idx}] <{tag}> type='{inp_type}' name='{inp_name}' id='{inp_id}' placeholder='{inp_placeholder}' visible={is_visible}")

        buttons = await page.locator("button, input[type='submit'], a[role='button']").all()
        print(f"\n--- Discovered Buttons ({len(buttons)}) ---")
        button_details = []
        for idx, el in enumerate(buttons):
            text = (await el.text_content() or "").strip()
            btn_type = await el.get_attribute("type") or ""
            btn_id = await el.get_attribute("id") or ""
            is_visible = await el.is_visible()
            info = {
                "index": idx,
                "text": text,
                "type": btn_type,
                "id": btn_id,
                "visible": is_visible
            }
            button_details.append(info)
            print(f"  [{idx}] <button> text='{text}' type='{btn_type}' id='{btn_id}' visible={is_visible}")

        # Check for MFA / CAPTCHA indicators
        captcha_indicators = await page.locator("iframe[src*='recaptcha'], iframe[src*='hcaptcha'], iframe[src*='turnstile'], .g-recaptcha, .h-captcha, .cf-turnstile").all()
        has_captcha = len(captcha_indicators) > 0
        print(f"\n[?] CAPTCHA detected: {has_captcha}")

        inventory_data = {
            "initial_url": APP_URL,
            "resolved_url": current_url,
            "page_title": title,
            "captcha_detected": has_captcha,
            "inputs": input_details,
            "buttons": button_details,
            "console_logs": console_logs[:20]
        }
        inventory_summary_path = REPORTS_DIR / "phase1_discovery_summary.json"
        inventory_summary_path.write_text(json.dumps(inventory_data, indent=2), encoding="utf-8")
        print(f"\n[+] Summary saved to: {inventory_summary_path}")

        print("\n=======================================================")
        print("PHASE 1 LOGIN PAGE INSPECTION COMPLETE.")
        print("Browser remains open for 15 seconds to observe any dynamic redirects...")
        await page.wait_for_timeout(15000)

        await browser.close()
        print("[+] Browser closed cleanly.")

if __name__ == "__main__":
    asyncio.run(explore_phase1())
