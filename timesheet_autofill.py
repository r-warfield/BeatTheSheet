#!/usr/bin/env python3
"""
Timesheet Autofill Tool
Automatically fills in timesheet entries based on configuration in .env file
"""

import os
import sys
import time
import shutil
from pathlib import Path
from typing import List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
TIMESHEET_URL = os.getenv('TIMESHEET_URL', 'https://secure.collage.co/time_tracking')
FILL_DAYS = [day.strip() for day in os.getenv('FILL_DAYS', 'Monday,Tuesday,Wednesday,Thursday,Friday').split(',')]
IN_TIME = os.getenv('IN_TIME', '9:00am')
OUT_TIME = os.getenv('OUT_TIME', '5:00pm')
PROJECT_NAME = os.getenv('PROJECT_NAME', 'Build')
INITIAL_WAIT_TIME = int(os.getenv('INITIAL_WAIT_TIME', '30'))

# Create a dedicated Chrome profile directory for this script
CHROME_PROFILE_DIR = os.path.join(os.path.dirname(__file__), 'chrome_profile')

# Day name mapping (3-letter abbreviations used in the table)
DAY_MAPPING = {
    'Monday': 'Mon',
    'Tuesday': 'Tue',
    'Wednesday': 'Wed',
    'Thursday': 'Thu',
    'Friday': 'Fri',
    'Saturday': 'Sat',
    'Sunday': 'Sun'
}


def clear_saved_session():
    """Clear saved Chrome profile to force fresh login"""
    if os.path.exists(CHROME_PROFILE_DIR):
        print(f"Clearing saved session data from {CHROME_PROFILE_DIR}...")
        try:
            shutil.rmtree(CHROME_PROFILE_DIR)
            print("✓ Session cleared successfully!")
        except Exception as e:
            print(f"✗ Error clearing session: {e}")
    else:
        print("No saved session found.")


class TimesheetAutofill:
    def __init__(self):
        self.driver = None
        self.wait = None

    def setup_driver(self):
        """Initialize the Chrome WebDriver"""
        print("Setting up Chrome WebDriver...")

        # Create profile directory if it doesn't exist
        Path(CHROME_PROFILE_DIR).mkdir(parents=True, exist_ok=True)

        chrome_options = Options()
        # Don't run headless so user can see what's happening
        # chrome_options.add_argument('--headless')
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')

        # Set up persistent user data directory to save cookies and login sessions
        chrome_options.add_argument(f'--user-data-dir={CHROME_PROFILE_DIR}')
        chrome_options.add_argument('--profile-directory=Default')

        # Disable some automation flags to avoid detection
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)

        # Remove webdriver property
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    def open_page(self):
        """Open the timesheet page"""
        print(f"\nOpening {TIMESHEET_URL}...")
        self.driver.get(TIMESHEET_URL)

    def wait_for_user_login(self):
        """Wait for user to login and select pay period"""
        print(f"\n{'='*60}")
        print("PLEASE COMPLETE THE FOLLOWING STEPS:")
        print("1. Log in to your account if prompted")
        print("2. Select the correct Pay Period from the dropdown")
        print(f"\nYou have {INITIAL_WAIT_TIME} seconds to complete these steps.")
        print(f"{'='*60}\n")

        for remaining in range(INITIAL_WAIT_TIME, 0, -1):
            print(f"Autofill will start in {remaining} seconds... (Press Ctrl+C to cancel)", end='\r')
            time.sleep(1)
        print("\nStarting autofill process...")

    def find_row_by_day(self, day_abbr: str):
        """Find a table row by day abbreviation"""
        matching_rows = []
        try:
            # Find all table rows
            rows = self.driver.find_elements(By.CSS_SELECTOR, 'table tbody tr')

            for row in rows:
                # Look for the date cell containing the day abbreviation
                date_cells = row.find_elements(By.CSS_SELECTOR, 'td div div')
                for cell in date_cells:
                    if day_abbr in cell.text:
                        matching_rows.append(row)
                        break  # No need to check other cells in this row
        except Exception as e:
            print(f"Error finding row for {day_abbr}: {e}")

        return matching_rows

    def fill_time_input(self, input_element, time_value: str):
        """Fill in a time input field"""
        try:
            # Clear existing value and enter new time
            input_element.clear()
            input_element.send_keys(time_value)
            time.sleep(0.3)  # Small delay for the page to register the input
        except Exception as e:
            print(f"Error filling time input: {e}")

    def select_project(self, row, project_name: str):
        """Select a project from the dropdown"""
        try:
            # Find the select element in the row
            select_elements = row.find_elements(By.CSS_SELECTOR, 'select')

            if select_elements:
                select = select_elements[0]

                # Click to open the dropdown (select2)
                parent_div = select.find_element(By.XPATH, '..')
                select2_container = parent_div.find_element(By.CSS_SELECTOR, '.select2-container')
                select2_container.click()
                time.sleep(0.5)

                # Find and click the option with matching text
                try:
                    # Wait for dropdown options to appear
                    option = self.wait.until(
                        EC.element_to_be_clickable(
                            (By.XPATH, f"//li[contains(@class, 'select2-results__option') and contains(text(), '{project_name}')]")
                        )
                    )
                    option.click()
                    time.sleep(0.3)
                except TimeoutException:
                    print(f"Warning: Could not find project '{project_name}' in dropdown")
                    # Click somewhere else to close the dropdown
                    self.driver.find_element(By.TAG_NAME, 'body').click()

        except Exception as e:
            print(f"Error selecting project: {e}")

    def fill_day_row(self, day_name: str):
        """Fill in the timesheet for a specific day"""
        day_abbr = DAY_MAPPING.get(day_name)
        if not day_abbr:
            print(f"Invalid day name: {day_name}")
            return False

        print(f"Filling {day_name}...", end=' ')

        rows = self.find_row_by_day(day_abbr)
        if not rows:
            print(f"Could not find row for {day_name}")
            return False

        # Fill in each matching row
        for row in rows:
            try:
                # Find all input fields in this row
                inputs = row.find_elements(By.CSS_SELECTOR, 'input[type="text"]')

                if len(inputs) >= 2:
                    # First input is "In" time, second is "Out" time
                    self.fill_time_input(inputs[0], IN_TIME)
                    self.fill_time_input(inputs[1], OUT_TIME)

                    # Select project
                    self.select_project(row, PROJECT_NAME)

                    print("✓ Done")
                else:
                    print(f"Could not find time input fields")
            except Exception as e:
                print(f"✗ Error: {e}")

        return True

    def run(self):
        """Main execution flow"""
        try:
            # Check for command-line argument to clear session
            if len(sys.argv) > 1 and sys.argv[1] == '--clear-session':
                clear_saved_session()

            self.setup_driver()
            self.open_page()
            self.wait_for_user_login()

            print(f"\n{'='*60}")
            print("CONFIGURATION:")
            print(f"Days to fill: {', '.join(FILL_DAYS)}")
            print(f"In time: {IN_TIME}")
            print(f"Out time: {OUT_TIME}")
            print(f"Project: {PROJECT_NAME}")
            print(f"{'='*60}\n")

            # Fill in each configured day
            success_count = 0
            for day in FILL_DAYS:
                if self.fill_day_row(day):
                    success_count += 1
                time.sleep(0.5)  # Brief pause between rows

            print(f"\n{'='*60}")
            print(f"COMPLETE: Successfully filled {success_count}/{len(FILL_DAYS)} days")
            print(f"{'='*60}\n")

            # Keep browser open for user to review
            input("Press Enter to close the browser...")

        except KeyboardInterrupt:
            print("\n\nAutofill cancelled by user.")
        except Exception as e:
            print(f"\nError: {e}")
            import traceback
            traceback.print_exc()
        finally:
            if self.driver:
                self.driver.quit()


def main():
    """Entry point"""
    print("""
╔══════════════════════════════════════════════════════════╗
║         TIMESHEET AUTOFILL TOOL                          ║
╚══════════════════════════════════════════════════════════╝
    """)

    autofill = TimesheetAutofill()
    autofill.run()


if __name__ == "__main__":
    main()
