from playwright.sync_api import Page

class BasePage:
    """Base Page Object containing common attributes and methods."""
    
    def __init__(self, page: Page, base_url: str = "https://voice.coddlesuite.com"):
        self.page = page
        self.base_url = base_url

    def navigate(self, path: str = ""):
        target_url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}" if path else self.base_url
        self.page.goto(target_url, wait_until="networkidle")

    def get_title(self) -> str:
        return self.page.title()

    def get_current_url(self) -> str:
        return self.page.url

    def wait_for_url(self, pattern: str, timeout: int = 10000):
        self.page.wait_for_url(pattern, timeout=timeout)

    def is_visible(self, selector: str) -> bool:
        return self.page.locator(selector).is_visible()
