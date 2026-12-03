import re
import pytest
from playwright.sync_api import Page, expect

try:
    from pages.overview_page import OverviewPage
    from pages.login_page import LoginPage
    from config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD, BASE_URL
except ImportError:
    from automation.pages.overview_page import OverviewPage
    from automation.pages.login_page import LoginPage
    from automation.config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD, BASE_URL

@pytest.fixture(autouse=True)
def ensure_authenticated_dashboard(overview_page: OverviewPage, login_page: LoginPage, page: Page):
    """Ensure the user is authenticated on /app before running overview tests."""
    overview_page.navigate_to_app()
    
    # If unauthenticated and redirected to login, attempt login if credentials exist
    if "/login" in page.url:
        if TEST_USER_EMAIL and TEST_USER_PASSWORD:
            login_page.login(TEST_USER_EMAIL, TEST_USER_PASSWORD)
            page.wait_for_url("**/app**", timeout=15000)
        else:
            pytest.skip("Test requires authenticated session on /app. Run interactive_crawler.py or set TEST_USER_EMAIL/TEST_USER_PASSWORD in .env")

@pytest.mark.dashboard
class TestOverviewDashboard:
    """Test suite for Coddle Voice Overview Dashboard (voice.coddlesuite.com/app)."""

    def test_demo_account_banner_displayed(self, overview_page: OverviewPage):
        """TC-DASH-01: Verify top demo account warning banner with deletion timestamp."""
        assert overview_page.is_banner_visible(), "Demo account banner should be visible"
        banner_text = overview_page.get_banner_text()
        assert "Demo account" in banner_text, f"Unexpected banner text: {banner_text}"
        assert "deleted" in banner_text.lower(), "Banner should warn about data deletion"

    def test_sidebar_build_navigation_links(self, overview_page: OverviewPage, page: Page):
        """TC-DASH-02: Verify BUILD section navigation items (Overview, Agents, Knowledge, Test call)."""
        assert overview_page.is_visible(overview_page.NAV_OVERVIEW), "Overview nav item missing"
        assert overview_page.is_visible(overview_page.NAV_AGENTS), "Agents nav item missing"
        assert overview_page.is_visible(overview_page.NAV_KNOWLEDGE), "Knowledge nav item missing"
        assert overview_page.is_visible(overview_page.NAV_TEST_CALL), "Test call nav item missing"

    def test_sidebar_deploy_navigation_links(self, overview_page: OverviewPage):
        """TC-DASH-03: Verify DEPLOY section navigation items (Phone numbers, API keys, Widget, Webhooks, Integrations)."""
        assert overview_page.is_visible(overview_page.NAV_PHONE_NUMBERS), "Phone numbers nav item missing"
        assert overview_page.is_visible(overview_page.NAV_API_KEYS), "API keys nav item missing"
        assert overview_page.is_visible(overview_page.NAV_WIDGET), "Widget nav item missing"
        assert overview_page.is_visible(overview_page.NAV_WEBHOOKS), "Webhooks nav item missing"
        assert overview_page.is_visible(overview_page.NAV_INTEGRATIONS), "Integrations nav item missing"

    def test_sidebar_monitor_navigation_links(self, overview_page: OverviewPage):
        """TC-DASH-04: Verify MONITOR section navigation items (Calls, Billing)."""
        assert overview_page.is_visible(overview_page.NAV_CALLS), "Calls nav item missing"
        assert overview_page.is_visible(overview_page.NAV_BILLING), "Billing nav item missing"

    def test_hero_welcome_section_elements(self, overview_page: OverviewPage):
        """TC-DASH-05: Verify Hero welcome banner, greeting copy, and primary CTA buttons."""
        assert overview_page.is_visible(overview_page.HERO_CONTAINER), "Hero container not visible"
        assert overview_page.is_visible(overview_page.HERO_EDIT_AGENT_BTN), "Edit Agent button missing in hero"
        assert overview_page.is_visible(overview_page.HERO_NEW_AGENT_BTN), "+ New agent button missing in hero"

    def test_in_browser_voice_agent_card(self, overview_page: OverviewPage):
        """TC-DASH-06: Verify in-browser 'Talk to Agent' card and microphone call trigger."""
        assert overview_page.is_visible(overview_page.TALK_AGENT_CARD), "'Talk to agent' card missing"
        assert overview_page.is_visible(overview_page.TALK_MIC_BUTTON), "Microphone call action missing"

    def test_kpi_metric_cards_rendering_and_formats(self, overview_page: OverviewPage):
        """TC-DASH-07: Verify real-time KPI metrics (Calls this month, Minutes used, Avg response time, Balance)."""
        calls_txt = overview_page.get_calls_this_month_text()
        assert "Calls this month" in calls_txt, "Calls this month card missing"
        assert "Since the 1st" in calls_txt

        minutes_txt = overview_page.get_minutes_used_text()
        assert "Minutes used" in minutes_txt, "Minutes used card missing"
        assert "Since the 1st" in minutes_txt

        resp_txt = overview_page.get_response_time_text()
        assert "Avg. response time" in resp_txt, "Avg response time card missing"
        assert "ms" in resp_txt, "Response time should show 'ms' unit"

        balance_txt = overview_page.get_balance_text()
        assert "Balance" in balance_txt, "Balance card missing"
        assert "₹" in balance_txt or "Top up" in balance_txt, "Balance card should contain currency/top-up action"

    def test_top_up_action_clickable(self, overview_page: OverviewPage):
        """TC-DASH-08: Verify Top up link is visible and interactable."""
        assert overview_page.is_visible(overview_page.TOP_UP_ACTION), "Top up link not visible"

    def test_lower_section_widgets_present(self, overview_page: OverviewPage):
        """TC-DASH-09: Verify 'Getting started' and 'Your agents' widgets are rendered."""
        assert overview_page.is_visible(overview_page.GETTING_STARTED_SECTION), "'Getting started' section missing"
        assert overview_page.is_visible(overview_page.YOUR_AGENTS_SECTION), "'Your agents' section missing"
        assert overview_page.is_visible(overview_page.VIEW_ALL_AGENTS_LINK), "'View all' agents link missing"
