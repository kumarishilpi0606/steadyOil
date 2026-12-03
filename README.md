# Coddle Voice - Python Playwright Automation Suite

End-to-end functional automation test suite for **Coddle Voice** (`https://voice.coddlesuite.com/`) built using Python, Playwright, and Pytest following the Page Object Model (POM) architecture.

## Project Structure

```
automation/
├── config/             # Centralized environment and test run configurations
│   ├── __init__.py
│   └── settings.py
├── data/               # Test data files (JSON/CSV)
├── pages/              # Page Object Model classes
│   └── __init__.py
├── reports/            # Execution reports and screenshots on failure
├── tests/              # Test suites grouped by module
│   └── __init__.py
├── utils/              # Reusable helpers and custom assertions
│   └── __init__.py
├── .env.example        # Environment variables template
├── pytest.ini          # Pytest configuration and test runner options
├── requirements.txt    # Python dependencies
└── README.md           # Documentation
```

## Setup & Installation

1. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. Configure environment variables:
   ```bash
   cp .env.example .env
   # Edit .env to add test credentials if needed
   ```

4. Run tests:
   ```bash
   pytest
   ```

