import pytest
from playwright.sync_api import Page, expect

try:
    from pages.agents_page import AgentsPage
    from pages.login_page import LoginPage
    from config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD
except ImportError:
    from automation.pages.agents_page import AgentsPage
    from automation.pages.login_page import LoginPage
    from automation.config.settings import TEST_USER_EMAIL, TEST_USER_PASSWORD

@pytest.fixture(autouse=True)
def ensure_authenticated_agents(agents_page: AgentsPage, login_page: LoginPage, page: Page):
    """Ensure the user is authenticated on /app/agents before running tests."""
    agents_page.navigate_to_agents()
    
    # If unauthenticated and redirected to login, attempt login if credentials exist
    if "/login" in page.url:
        if TEST_USER_EMAIL and TEST_USER_PASSWORD:
            login_page.login(TEST_USER_EMAIL, TEST_USER_PASSWORD)
            page.wait_for_url("**/app/agents**", timeout=15000)
        else:
            pytest.skip("Test requires authenticated session on /app/agents. Run interactive_crawler.py or set TEST_USER_EMAIL/TEST_USER_PASSWORD in .env")

@pytest.mark.agents
class TestAgents:
    """Test suite for Coddle Voice Agents Module (voice.coddlesuite.com/app/agents)."""

    def test_agents_page_renders_correctly(self, agents_page: AgentsPage, page: Page):
        """TC-AGT-01: Verify Agents page header, title, and 'New agent' action button."""
        assert "/app/agents" in page.url, f"Unexpected URL: {page.url}"
        assert "Agents" in agents_page.get_title(), f"Unexpected title: {agents_page.get_title()}"
        assert agents_page.is_visible(agents_page.NEW_AGENT_BTN), "'New agent' button should be visible"

    def test_existing_agents_list_displayed(self, agents_page: AgentsPage):
        """TC-AGT-02: Verify existing agent cards are displayed in the fleet list."""
        agent_count = agents_page.get_agent_count()
        assert agent_count > 0, f"Expected at least 1 agent, found: {agent_count}"
        
        agent_names = agents_page.get_agent_names()
        assert len(agent_names) > 0, "Agent names list should not be empty"
        assert any("Aswini" in name or "Receptionist" in name or "Football" in name for name in agent_names), \
            f"Expected known agent not found in {agent_names}"

    def test_agent_card_metadata_rendered(self, agents_page: AgentsPage):
        """TC-AGT-03: Verify agent cards render greeting quote, voice model, and language."""
        cards = agents_page.get_agent_cards()
        assert len(cards) > 0, "No agent cards available to verify metadata"
        
        first_card_text = cards[0].inner_text()
        assert "Aria" in first_card_text or "English" in first_card_text or "Hello" in first_card_text, \
            f"Card metadata missing voice/language/greeting: {first_card_text}"

    def test_navigation_to_new_agent_screen(self, agents_page: AgentsPage, page: Page):
        """TC-AGT-04: Verify clicking 'New agent' navigates to the agent creation wizard."""
        agents_page.click_new_agent()
        
        assert "/app/agents/new" in page.url
        assert agents_page.is_visible(agents_page.NAME_INPUT), "Agent name input field should be visible"
        assert agents_page.is_visible(agents_page.CREATE_AGENT_BTN), "'Create agent' submit button should be visible"

    def test_new_agent_mandatory_name_validation(self, agents_page: AgentsPage, page: Page):
        """TC-AGT-05: Verify client-side required validation when Agent Name is cleared and empty."""
        agents_page.navigate_to_new_agent()
        
        # The input has default value 'Receptionist'; clear it to test mandatory validation
        agents_page.clear_agent_name()
        
        # Attempt submission with empty name
        agents_page.click_create_agent()
        
        assert not agents_page.is_name_valid(), "Agent name should fail validity check when empty"
        val_msg = agents_page.get_name_validation_message()
        assert len(val_msg) > 0, "Browser validation message should not be empty for required name field"
        assert "/app/agents/new" in page.url, "Form should not submit with empty name"

    def test_new_agent_template_chips_interaction(self, agents_page: AgentsPage):
        """TC-AGT-06: Verify template chips (Receptionist, Appointment booking, Lead qualification) are clickable."""
        agents_page.navigate_to_new_agent()
        
        chips = agents_page.page.locator(agents_page.TEMPLATE_CHIPS).all()
        assert len(chips) >= 3, f"Expected at least 3 template chips, found: {len(chips)}"
        
        agents_page.click_template_chip("Receptionist")
        agents_page.click_template_chip("Appointment booking")

    def test_new_agent_language_selection(self, agents_page: AgentsPage):
        """TC-AGT-07: Verify language dropdown contains supported localized voices."""
        agents_page.navigate_to_new_agent()
        assert agents_page.is_visible(agents_page.LANGUAGE_SELECT), "Language select dropdown should be visible"
        
        options = agents_page.page.locator(f"{agents_page.LANGUAGE_SELECT} option").all_inner_texts()
        assert len(options) > 1, f"Expected multiple languages, found: {options}"

    def test_click_agent_navigates_to_details_editor(self, agents_page: AgentsPage, page: Page):
        """TC-AGT-08: Verify clicking an agent card navigates to its configuration and details editor."""
        agents_page.navigate_to_agents()
        names = agents_page.get_agent_names()
        target_agent = names[0]
        
        agents_page.click_agent_by_name(target_agent)
        
        assert "/app/agents/" in page.url
        assert agents_page.is_visible(agents_page.SAVE_CHANGES_BTN), "'Save changes' button should be visible in editor"

    def test_agent_details_action_buttons(self, agents_page: AgentsPage, page: Page):
        """TC-AGT-09: Verify action buttons (Test call, Call me, Add tool) are available on agent editor."""
        agents_page.navigate_to_agents()
        names = agents_page.get_agent_names()
        target_agent = names[0]
        agents_page.click_agent_by_name(target_agent)
        
        assert agents_page.is_visible(agents_page.TEST_CALL_BTN), "'Test call' button should be visible"
        assert agents_page.is_visible(agents_page.CALL_ME_BTN), "'Call me' button should be visible"
        assert agents_page.is_visible(agents_page.ADD_TOOL_BTN), "'Add tool' button should be visible"
