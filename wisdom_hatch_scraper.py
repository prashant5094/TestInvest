#!/usr/bin/env python3
"""
Wisdom Hatch Fund Details Scraper
Fetches all fund details from Wisdom Hatch and saves to JSON
"""

import os
import json
import logging
import time
from datetime import datetime
from typing import List, Dict, Any
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

WISDOM_HATCH_URL = "https://wisdomhatch.com/akshat-fund2/"
OUTPUT_FILE = "fund_details.json"


class WisdomHatchScraper:
    def __init__(self, auth_token: str = None):
        self.auth_token = auth_token or os.getenv("WISDOM_HATCH_TOKEN")
        self.session = requests.Session()
        self.driver = None

    def setup_selenium(self):
        """Initialize Selenium WebDriver for JavaScript-heavy content"""
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        self.driver = webdriver.Chrome(options=options)

    def login_with_google(self, email: str, password: str = None):
        """Login to Wisdom Hatch using Google credentials"""
        logger.info("Initiating Google login...")
        try:
            self.setup_selenium()
            self.driver.get(WISDOM_HATCH_URL)

            # Wait for Google login button and click
            google_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Google')] | //a[contains(text(), 'Google')]"))
            )
            google_button.click()

            # Handle Google login
            self.driver.switch_to.window(self.driver.window_handles[-1])
            email_input = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "identifierId"))
            )
            email_input.send_keys(email)
            self.driver.find_element(By.ID, "identifierNext").click()

            # If password needed
            if password:
                password_input = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "password"))
                )
                password_input.send_keys(password)
                self.driver.find_element(By.ID, "passwordNext").click()

            # Wait for redirect back
            WebDriverWait(self.driver, 15).until(
                lambda d: WISDOM_HATCH_URL.rstrip('/') in d.current_url
            )
            logger.info("Google login successful")

            # Get session cookies
            cookies = self.driver.get_cookies()
            for cookie in cookies:
                self.session.cookies.set(cookie['name'], cookie['value'])

        except Exception as e:
            logger.error(f"Google login failed: {e}")
            raise
        finally:
            if self.driver:
                self.driver.quit()

    def login_with_token(self):
        """Login using saved authentication token"""
        if not self.auth_token:
            raise ValueError("No authentication token provided")
        self.session.headers.update({
            "Authorization": f"Bearer {self.auth_token}"
        })
        logger.info("Using authentication token")

    def scrape_funds(self) -> List[Dict[str, Any]]:
        """Scrape all fund details from the page"""
        logger.info(f"Fetching fund details from {WISDOM_HATCH_URL}")

        try:
            response = self.session.get(WISDOM_HATCH_URL, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            funds = []

            # Adjust selectors based on actual page structure
            # This is a template - selectors need to be updated for the actual site
            fund_elements = soup.find_all(['div', 'article'], class_=['fund', 'fund-card', 'fund-item'])

            if not fund_elements:
                logger.warning("No fund elements found with default selectors. Trying alternative selectors...")
                fund_elements = soup.find_all('div', class_=lambda x: x and 'fund' in x.lower())

            for element in fund_elements:
                try:
                    fund_data = self._extract_fund_data(element)
                    if fund_data:
                        funds.append(fund_data)
                        logger.info(f"Extracted fund: {fund_data.get('name', 'Unknown')}")
                except Exception as e:
                    logger.warning(f"Error extracting fund data: {e}")
                    continue

            logger.info(f"Successfully scraped {len(funds)} funds")
            return funds

        except requests.RequestException as e:
            logger.error(f"Failed to fetch page: {e}")
            raise

    def _extract_fund_data(self, element) -> Dict[str, Any]:
        """Extract individual fund details from an element"""
        fund = {}

        # Common selectors - adjust based on actual HTML structure
        selectors = {
            'name': ['h2', 'h3', '.fund-name', '.title'],
            'description': ['p', '.description', '.fund-description'],
            'value': ['.value', '.amount', '.size', '[data-value]'],
            'performance': ['.performance', '.return', '[data-performance]'],
            'link': ['a'],
        }

        for key, selector_list in selectors.items():
            for selector in selector_list:
                el = element.select_one(selector)
                if el:
                    if key == 'link':
                        fund[key] = el.get('href', '')
                    else:
                        fund[key] = el.get_text(strip=True)
                    break

        return fund if fund else None

    def save_to_json(self, funds: List[Dict[str, Any]]):
        """Save fund details to JSON file"""
        output = {
            "timestamp": datetime.now().isoformat(),
            "source": WISDOM_HATCH_URL,
            "total_funds": len(funds),
            "funds": funds
        }

        with open(OUTPUT_FILE, 'w') as f:
            json.dump(output, f, indent=2)

        logger.info(f"Fund details saved to {OUTPUT_FILE}")

    def sync(self):
        """Complete sync workflow"""
        try:
            self.login_with_token()
            funds = self.scrape_funds()
            self.save_to_json(funds)
            logger.info("Sync completed successfully")
            return funds
        except Exception as e:
            logger.error(f"Sync failed: {e}")
            raise


def main():
    """Main entry point"""
    scraper = WisdomHatchScraper()

    # Try token-based login first
    try:
        scraper.sync()
    except ValueError:
        # Fall back to interactive Google login
        logger.info("No token found. Using interactive Google login...")
        email = input("Enter your Google email: ")
        password = input("Enter your Google password (or press Enter to skip): ") or None
        scraper.login_with_google(email, password)
        funds = scraper.scrape_funds()
        scraper.save_to_json(funds)


if __name__ == "__main__":
    main()
