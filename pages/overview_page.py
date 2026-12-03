from playwright.sync_api import Page, Locator
try:
    from pages.base_page import BasePage
except ImportError:
    from automation.pages.base_page import BasePage

class OverviewPage(BasePage):
    """Page Object for Coddle Voice / Dialo Overview Dashboard (voice.coddlesuite.com/app)."""

    # Top Banner
    DEMO_BANNER = "div:has-text('Demo account')"
    
    # Left Sidebar Navigation Groups & Links
    # Group: BUILD
    NAV_OVERVIEW = "a:has-text('Overview')"
    NAV_AGENTS = "a:has-text('Agents')"
    NAV_KNOWLEDGE = "a:has-text('Knowledge')"
    NAV_TEST_CALL = "a:has-text('Test call')"
    
    # Group: DEPLOY
    NAV_PHONE_NUMBERS = "a:has-text('Phone numbers')"
    NAV_API_KEYS = "a:has-text('API keys')"
    NAV_WIDGET = "a:has-text('Widget')"
    NAV_WEBHOOKS = "a:has-text('Webhooks')"
    NAV_INTEGRATIONS = "a:has-text('Integrations')"
    
    # Group: MONITOR
    NAV_CALLS = "a:has-text('Calls')"
    NAV_BILLING = "a:has-text('Billing')"
    
    # Hero Section
    HERO_CONTAINER = "div:has-text('Good afternoon')"
    HERO_EDIT_AGENT_BTN = "button:has-text('Edit'), a:has-text('Edit')"
    HERO_NEW_AGENT_BTN = "button:has-text('New agent'), a:has-text('New agent')"
    
    # In-Browser Call Card ("Talk to Aswini V")
    TALK_AGENT_CARD = "div:has-text('Talk to')"
    TALK_MIC_BUTTON = "button:has-text('Talk to'), div:has-text('Talk to') button, [aria-label*='mic'], [class*='mic']"
    
    # Metric / KPI Cards
    METRIC_CALLS_CARD = "div:has-text('Calls this month')"
    METRIC_MINUTES_CARD = "div:has-text('Minutes used')"
    METRIC_RESPONSE_TIME_CARD = "div:has-text('Avg. response time')"
    METRIC_BALANCE_CARD = "div:has-text('Balance')"
    TOP_UP_ACTION = "a:has-text('Top up'), button:has-text('Top up')"
    
    # Lower Section
    GETTING_STARTED_SECTION = "div:has-text('Getting started')"
    YOUR_AGENTS_SECTION = "div:has-text('Your agents')"
    VIEW_ALL_AGENTS_LINK = "a:has-text('View all')"

    def __init__(self, page: Page, base_url: str = "https://voice.coddlesuite.com"):
        super().__init__(page, base_url)

    def navigate_to_app(self):
        self.navigate("/app")

    def get_banner_text(self) -> str:
        return self.page.locator(self.DEMO_BANNER).first.inner_text().strip()

    def is_banner_visible(self) -> bool:
        return self.page.locator(self.DEMO_BANNER).first.is_visible()

    # Navigation clicks
    def click_overview(self):
        self.page.click(self.NAV_OVERVIEW)

    def click_agents(self):
        self.page.click(self.NAV_AGENTS)

    def click_knowledge(self):
        self.page.click(self.NAV_KNOWLEDGE)

    def click_test_call(self):
        self.page.click(self.NAV_TEST_CALL)

    def click_phone_numbers(self):
        self.page.click(self.NAV_PHONE_NUMBERS)

    def click_api_keys(self):
        self.page.click(self.NAV_API_KEYS)

    def click_widget(self):
        self.page.click(self.NAV_WIDGET)

    def click_webhooks(self):
        self.page.click(self.NAV_WEBHOOKS)

    def click_integrations(self):
        self.page.click(self.NAV_INTEGRATIONS)

    def click_calls(self):
        self.page.click(self.NAV_CALLS)

    def click_billing(self):
        self.page.click(self.NAV_BILLING)

    # Hero actions
    def click_edit_agent(self):
        self.page.click(self.HERO_EDIT_AGENT_BTN)

    def click_new_agent(self):
        self.page.click(self.HERO_NEW_AGENT_BTN)

    # Top up action
    def click_top_up(self):
        self.page.click(self.TOP_UP_ACTION)

    # KPI extractors
    def get_calls_this_month_text(self) -> str:
        return self.page.locator(self.METRIC_CALLS_CARD).first.inner_text()

    def get_minutes_used_text(self) -> str:
        return self.page.locator(self.METRIC_MINUTES_CARD).first.inner_text()

    def get_response_time_text(self) -> str:
        return self.page.locator(self.METRIC_RESPONSE_TIME_CARD).first.inner_text()

    def get_balance_text(self) -> str:
        return self.page.locator(self.METRIC_BALANCE_CARD).first.inner_text()
