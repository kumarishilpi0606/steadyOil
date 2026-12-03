import os
import pytest
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

try:
    from config.settings import BASE_URL, HEADLESS, SLOW_MO
    from pages.login_page import LoginPage
    from pages.overview_page import OverviewPage
    from pages.agents_page import AgentsPage
except ImportError:
    from automation.config.settings import BASE_URL, HEADLESS, SLOW_MO
    from automation.pages.login_page import LoginPage
    from automation.pages.overview_page import OverviewPage
    from automation.pages.agents_page import AgentsPage

REPORTS_DIR = Path(__file__).resolve().parent / "reports"
SCREENSHOTS_DIR = REPORTS_DIR / "screenshots"
AUTH_STATE_PATH = Path(__file__).resolve().parent / "config" / "auth_state.json"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

@pytest.fixture(scope="session")
def browser_instance():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(
                channel="chrome",
                headless=HEADLESS,
                slow_mo=SLOW_MO
            )
        except Exception:
            browser = p.chromium.launch(
                headless=HEADLESS,
                slow_mo=SLOW_MO
            )
        yield browser
        browser.close()

@pytest.fixture
def context(browser_instance: Browser):
    context_args = {
        "viewport": {"width": 1440, "height": 900}
    }
    if AUTH_STATE_PATH.exists():
        context_args["storage_state"] = str(AUTH_STATE_PATH)
        
    context = browser_instance.new_context(**context_args)
    yield context
    context.close()

@pytest.fixture
def page(context: BrowserContext, request):
    page = context.new_page()
    yield page
    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        test_name = request.node.name
        screenshot_path = SCREENSHOTS_DIR / f"{test_name}_failed.png"
        page.screenshot(path=str(screenshot_path), full_page=True)
    page.close()

@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page, base_url=BASE_URL)

@pytest.fixture
def overview_page(page: Page) -> OverviewPage:
    return OverviewPage(page, base_url=BASE_URL)

@pytest.fixture
def agents_page(page: Page) -> AgentsPage:
    return AgentsPage(page, base_url=BASE_URL)

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
