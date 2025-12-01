# Timesheet Autofill Tool

Automatically fills in your timesheet entries using Selenium WebDriver.

## Features

- Opens the timesheet page in Chrome
- **Remembers your login** - only need to sign in once!
- Gives you time to select the correct pay period
- Automatically fills in specified days with configured times and project
- Fully customizable via `.env` file

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure settings:**
   Edit the `.env` file to customize your settings:
   - `FILL_DAYS`: Which days of the week to fill (comma-separated)
   - `IN_TIME`: Clock-in time (e.g., `9:00am`)
   - `OUT_TIME`: Clock-out time (e.g., `5:00pm`)
   - `PROJECT_NAME`: The project to select (must match exactly as shown in dropdown)
   - `INITIAL_WAIT_TIME`: How many seconds to wait before starting autofill

## Usage

1. **Run the script:**
   ```bash
   python timesheet_autofill.py
   ```

2. **First time only - Log in:**
   - The browser will open to the timesheet page
   - **Log in with your credentials** (only needed the first time!)
   - Your session will be saved for future runs

3. **Every time - Select pay period:**
   - Select the correct Pay Period from the dropdown
   - Wait for the countdown to complete (or the script will start automatically)

4. **Review and submit:**
   - The script will fill in the configured days
   - Review the entries to make sure they're correct
   - Submit your timesheet manually when ready

## Session Persistence

The script saves your login session in a `chrome_profile` folder. This means:
- ✅ **First run**: You'll need to log in manually
- ✅ **All future runs**: Automatically logged in - just select the pay period!
- 🔒 **Privacy**: The profile data is excluded from git via `.gitignore`

If you ever need to log in with a different account, simply delete the `chrome_profile` folder and run the script again.

### Clear Saved Session

To force a fresh login (useful when switching accounts or if session expires):

```bash
python timesheet_autofill.py --clear-session
```

This will delete the saved session data and prompt you to log in again.

## Configuration Examples

### Example 1: Standard work week (Mon-Fri, 9-5)
```env
FILL_DAYS=Monday,Tuesday,Wednesday,Thursday,Friday
IN_TIME=9:00am
OUT_TIME=5:00pm
PROJECT_NAME=Build
```

### Example 2: Part-time schedule
```env
FILL_DAYS=Monday,Wednesday,Friday
IN_TIME=10:00am
OUT_TIME=3:00pm
PROJECT_NAME=Testing & Quality
```

### Example 3: Custom schedule
```env
FILL_DAYS=Tuesday,Wednesday,Thursday
IN_TIME=8:30am
OUT_TIME=4:30pm
PROJECT_NAME=Process & Equipment Development/Engineering
```

## Available Projects

Based on the timesheet, available projects include:
- Admin - SRED Ineligible
- Build
- Coating
- Commercialization - SRED Ineligible
- Controller/Driver/Integration Development
- Electrolyte Development
- Eureka (IRAP) - SRED Ineligible
- Facilities - SRED Ineligible
- Health & Safety - SRED Ineligible
- IP - SRED Ineligible
- Ink and Film Development
- NGEN - SRED Ineligible
- Other - SRED Eligible
- Other- SRED Ineligible
- Process & Equipment Development/Engineering
- QC - SRED Ineligible
- Sale and Marketing - SRED Ineligible
- Software - SRED Ineligible
- Testing & Quality

**Note:** The project name in `.env` must match exactly (including capitalization, spaces, and special characters).

## Troubleshooting

- **"Could not find project"**: Make sure the `PROJECT_NAME` in `.env` matches exactly with the dropdown options
- **Browser closes too quickly**: The script waits for you to press Enter before closing
- **Login issues**: Make sure you log in within the `INITIAL_WAIT_TIME` period
- **Wrong pay period**: Select the correct pay period before the countdown completes

## Safety

- The browser window stays open so you can see what's happening
- No data is submitted automatically - you must review and submit manually
- Press `Ctrl+C` at any time to cancel the autofill process
