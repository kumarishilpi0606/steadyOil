from typing import List
from playwright.sync_api import Page, Locator
try:
    from pages.base_page import BasePage
except ImportError:
    from automation.pages.base_page import BasePage

class AgentsPage(BasePage):
    """Page Object for Coddle Voice Agents Module (voice.coddlesuite.com/app/agents)."""

    # Agents List View Locators
    PAGE_HEADING = "h1, [class*='title'], span.eyebrow:has-text('AGENTS')"
    NEW_AGENT_BTN = "a.button:has-text('New agent'), a[href='/app/agents/new']"
    AGENT_CARDS = "a.card.agent"
    DEMO_BANNER = "div:has-text('Demo account')"

    # New Agent Form Locators (/app/agents/new)
    NAME_INPUT = "#name"
    FIRST_MESSAGE_INPUT = "#first"
    PROMPT_TEXTAREA = "#prompt"
    CONSENT_INPUT = "#consent"
    LANGUAGE_SELECT = "#language"
    VOICE_RADIOS = "input[name='voice']"
    TURN_RADIOS = "input[name='turn']"
    ENGINE_RADIOS = "input[name='engine']"
    TEMPLATE_CHIPS = "button.chip"
    CREATE_AGENT_BTN = "button[type='submit']:has-text('Create agent')"

    # Agent Details / Editor Locators (/app/agents/<id>)
    SAVE_CHANGES_BTN = "button[type='submit']:has-text('Save changes')"
    DELETE_AGENT_BTN = "button:has-text('Delete')"
    TEST_CALL_BTN = "a:has-text('Test call'), button:has-text('Test call')"
    CALL_ME_BTN = "button:has-text('Call me')"
    ADD_TOOL_BTN = "button:has-text('Add tool')"
    ADD_SERVER_BTN = "button:has-text('Add server')"

    def __init__(self, page: Page, base_url: str = "https://voice.coddlesuite.com"):
        super().__init__(page, base_url)

    def navigate_to_agents(self):
        self.navigate("/app/agents")
        self.page.wait_for_selector(self.NEW_AGENT_BTN, timeout=15000)

    def navigate_to_new_agent(self):
        self.navigate("/app/agents/new")
        self.page.wait_for_selector(self.NAME_INPUT, timeout=15000)

    def get_agent_cards(self) -> List[Locator]:
        self.page.wait_for_selector(self.AGENT_CARDS, timeout=10000)
        return self.page.locator(self.AGENT_CARDS).all()

    def get_agent_count(self) -> int:
        self.page.wait_for_selector(self.AGENT_CARDS, timeout=10000)
        return self.page.locator(self.AGENT_CARDS).count()

    def get_agent_names(self) -> List[str]:
        cards = self.get_agent_cards()
        names = []
        for card in cards:
            text = card.inner_text().strip().split("\n")[0]
            if text:
                names.append(text)
        return names

    def click_new_agent(self):
        self.page.click(self.NEW_AGENT_BTN)
        self.page.wait_for_selector(self.NAME_INPUT, timeout=15000)

    def click_agent_by_name(self, name: str):
        locator = self.page.locator(f"{self.AGENT_CARDS}:has-text('{name}')").first
        locator.click()
        self.page.wait_for_selector(self.SAVE_CHANGES_BTN, timeout=15000)

    # Form Interactions
    def enter_agent_name(self, name: str):
        self.page.fill(self.NAME_INPUT, name)

    def clear_agent_name(self):
        self.page.fill(self.NAME_INPUT, "")

    def enter_first_message(self, message: str):
        self.page.fill(self.FIRST_MESSAGE_INPUT, message)

    def enter_prompt(self, prompt: str):
        self.page.fill(self.PROMPT_TEXTAREA, prompt)

    def select_language(self, language_value: str):
        self.page.select_option(self.LANGUAGE_SELECT, language_value)

    def click_template_chip(self, chip_text: str):
        self.page.locator(f"{self.TEMPLATE_CHIPS}:has-text('{chip_text}')").click()

    def click_create_agent(self):
        self.page.click(self.CREATE_AGENT_BTN)

    def is_name_valid(self) -> bool:
        return self.page.evaluate(f"document.querySelector('{self.NAME_INPUT}').checkValidity()")

    def get_name_validation_message(self) -> str:
        return self.page.evaluate(f"document.querySelector('{self.NAME_INPUT}').validationMessage")
