import pytest
from playwright.sync_api import Page

try:
    from pages.login_page import LoginPage
    from config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD
except ImportError:
    from automation.pages.login_page import LoginPage
    from automation.config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD

@pytest.mark.auth
class TestLogin:
    """Test suite for Coddle Voice / Dialo Authentication & Login Module."""

    def test_login_page_renders_correctly(self, login_page: LoginPage):
        """TC-LOG-01: Verify all mandatory elements render on Login page."""
        login_page.navigate_to_login()
        
        assert "Log in" in login_page.get_title(), f"Unexpected page title: {login_page.get_title()}"
        assert login_page.is_visible(login_page.EMAIL_INPUT), "Email input is not visible"
        assert login_page.is_visible(login_page.PASSWORD_INPUT), "Password input is not visible"
        assert login_page.is_visible(login_page.LOGIN_BUTTON), "Login button is not visible"
        assert login_page.is_visible(login_page.FORGOT_PASSWORD_LINK), "Forgot password link is not visible"
        assert login_page.is_visible(login_page.SIGNUP_LINK), "Sign up link is not visible"
        assert login_page.get_login_button_text() == "Log in"

    def test_invalid_username_displays_error(self, login_page: LoginPage):
        """TC-LOG-02: Verify error message when logging in with unregistered/invalid username."""
        login_page.navigate_to_login()
        login_page.login("unregistered_qa_test_user@example.com", "InvalidPassword123!")
        
        error_msg = login_page.get_error_message()
        assert "Incorrect email or password." in error_msg, f"Unexpected error text: {error_msg}"
        assert "/login" in login_page.get_current_url(), "Page redirected unexpectedly on invalid credentials"

    def test_invalid_password_displays_error(self, login_page: LoginPage):
        """TC-LOG-03: Verify error message when logging in with invalid password."""
        login_page.navigate_to_login()
        login_page.login("user.test@coddlesuite.com", "DefinitelyWrongPassword!999")
        
        error_msg = login_page.get_error_message()
        assert "Incorrect email or password." in error_msg, f"Unexpected error text: {error_msg}"
        assert "/login" in login_page.get_current_url(), "Page redirected unexpectedly on invalid credentials"

    def test_empty_username_validation(self, login_page: LoginPage):
        """TC-LOG-04: Verify client-side mandatory validation when username/email is empty."""
        login_page.navigate_to_login()
        login_page.enter_password("SomePassword123!")
        login_page.click_login()
        
        assert not login_page.is_email_valid(), "Email input should fail validity check when empty"
        val_msg = login_page.get_email_validation_message()
        assert len(val_msg) > 0, "Validation message should not be empty for required email field"
        assert "/login" in login_page.get_current_url()

    def test_empty_password_validation(self, login_page: LoginPage):
        """TC-LOG-05: Verify client-side mandatory validation when password is empty."""
        login_page.navigate_to_login()
        login_page.enter_email("valid_format@example.com")
        login_page.click_login()
        
        assert not login_page.is_password_valid(), "Password input should fail validity check when empty"
        val_msg = login_page.get_password_validation_message()
        assert len(val_msg) > 0, "Validation message should not be empty for required password field"
        assert "/login" in login_page.get_current_url()

    def test_invalid_email_format_validation(self, login_page: LoginPage):
        """TC-LOG-06: Verify format validation when email format is malformed."""
        login_page.navigate_to_login()
        login_page.enter_email("invalid_plain_text_without_at")
        login_page.enter_password("Secret123!")
        login_page.click_login()
        
        assert not login_page.is_email_valid(), "Email input should fail validity check on invalid format"
        assert "/login" in login_page.get_current_url()

    def test_password_field_masked(self, login_page: LoginPage):
        """TC-LOG-07: Verify password field masks input characters with type='password'."""
        login_page.navigate_to_login()
        login_page.enter_password("MySuperSecretPassword")
        
        pwd_type = login_page.get_password_input_type()
        assert pwd_type == "password", f"Expected type='password', but found '{pwd_type}'"

    def test_forgot_password_link_navigation(self, login_page: LoginPage):
        """TC-LOG-08: Verify 'Forgot password?' link navigates to recovery page."""
        login_page.navigate_to_login()
        login_page.click_forgot_password()
        
        login_page.wait_for_url("**/forgot")
        assert "/forgot" in login_page.get_current_url()
        assert "Reset password" in login_page.get_title()

    def test_login_button_behaviour_and_enter_submit(self, login_page: LoginPage):
        """TC-LOG-09: Verify Login button behavior and form submission via Enter key."""
        login_page.navigate_to_login()
        assert login_page.is_login_button_enabled(), "Login button should be enabled by default"
        
        # Test keyboard Enter submission inside password field
        login_page.enter_email("dummy_qa_user@example.com")
        login_page.enter_password("wrong_password")
        login_page.press_enter_in_password()
        
        error_msg = login_page.get_error_message()
        assert "Incorrect email or password." in error_msg, "Enter key should trigger form submission"

    def test_session_handling_unauthenticated(self, login_page: LoginPage, page: Page):
        """TC-LOG-10: Verify session cookies/storage are clean before login."""
        login_page.navigate_to_login()
        cookies = page.context.cookies()
        auth_cookies = [c for c in cookies if "token" in c["name"].lower() or "session" in c["name"].lower() or "auth" in c["name"].lower()]
        assert len(auth_cookies) == 0, f"Found unexpected auth cookies in clean session: {auth_cookies}"

    def test_valid_login(self, login_page: LoginPage):
        """TC-LOG-11: Verify successful login with valid credentials (when configured in .env)."""
        if not TEST_USER_EMAIL or not TEST_USER_PASSWORD:
            pytest.skip("TEST_USER_EMAIL and TEST_USER_PASSWORD not configured in .env")
            
        login_page.navigate_to_login()
        login_page.login(TEST_USER_EMAIL, TEST_USER_PASSWORD)
        
        # Wait for redirect to internal portal
        login_page.wait_for_url("**/dashboard**", timeout=15000)
        assert "/dashboard" in login_page.get_current_url(), f"Login failed to redirect. Current URL: {login_page.get_current_url()}"
