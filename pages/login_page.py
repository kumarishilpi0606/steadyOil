from playwright.sync_api import Page
try:
    from pages.base_page import BasePage
except ImportError:
    from automation.pages.base_page import BasePage

class LoginPage(BasePage):
    """Page Object for Coddle Voice / Dialo Login Screen."""

    # Locators
    EMAIL_INPUT = "#email"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_ALERT = ".alert"
    FORGOT_PASSWORD_LINK = "a[href='/forgot']"
    SIGNUP_LINK = "a[href='/signup']"
    BRAND_LOGO = "a.brand"
    PAGE_HEADING = "h1.display"

    def __init__(self, page: Page, base_url: str = "https://voice.coddlesuite.com"):
        super().__init__(page, base_url)

    def navigate_to_login(self):
        self.navigate("/login")
        self.page.wait_for_selector(self.EMAIL_INPUT)

    def enter_email(self, email: str):
        self.page.fill(self.EMAIL_INPUT, email)

    def enter_password(self, password: str):
        self.page.fill(self.PASSWORD_INPUT, password)

    def click_login(self):
        self.page.click(self.LOGIN_BUTTON)

    def login(self, email: str, password: str):
        self.enter_email(email)
        self.enter_password(password)
        self.click_login()

    def press_enter_in_password(self):
        self.page.press(self.PASSWORD_INPUT, "Enter")

    def get_error_message(self, timeout: int = 5000) -> str:
        locator = self.page.locator(self.ERROR_ALERT)
        locator.wait_for(state="visible", timeout=timeout)
        return locator.inner_text().strip()

    def is_error_displayed(self) -> bool:
        return self.page.locator(self.ERROR_ALERT).is_visible()

    def is_login_button_enabled(self) -> bool:
        return self.page.locator(self.LOGIN_BUTTON).is_enabled()

    def get_login_button_text(self) -> str:
        return self.page.locator(self.LOGIN_BUTTON).inner_text().strip()

    def get_password_input_type(self) -> str:
        return self.page.locator(self.PASSWORD_INPUT).get_attribute("type") or ""

    def is_email_valid(self) -> bool:
        return self.page.evaluate(f"document.querySelector('{self.EMAIL_INPUT}').checkValidity()")

    def is_password_valid(self) -> bool:
        return self.page.evaluate(f"document.querySelector('{self.PASSWORD_INPUT}').checkValidity()")

    def get_email_validation_message(self) -> str:
        return self.page.evaluate(f"document.querySelector('{self.EMAIL_INPUT}').validationMessage")

    def get_password_validation_message(self) -> str:
        return self.page.evaluate(f"document.querySelector('{self.PASSWORD_INPUT}').validationMessage")

    def click_forgot_password(self):
        self.page.click(self.FORGOT_PASSWORD_LINK)

    def click_signup(self):
        self.page.click(self.SIGNUP_LINK)
