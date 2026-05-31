# Wisdom Hatch Fund Details Scraper

Automated scraper for fetching and syncing all fund details from Wisdom Hatch.

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Authentication Setup

#### Option A: Using Authentication Token (Recommended)
1. Copy `.env.example` to `.env`
2. Add your Wisdom Hatch authentication token to `.env`:
   ```
   WISDOM_HATCH_TOKEN=your_token_here
   ```

#### Option B: Interactive Google Login
Run the scraper without a token and it will prompt for Google credentials:
```bash
python wisdom_hatch_scraper.py
```

### 3. Running the Scraper

#### One-time Sync
```bash
python wisdom_hatch_scraper.py
```
This will fetch all fund details and save to `fund_details.json`

#### Automated Sync (Background)
```bash
python sync_scheduler.py
```
This runs periodic syncs every 6 hours and logs all activity to `sync.log`

## Output Format

Fund details are saved to `fund_details.json`:
```json
{
  "timestamp": "2026-05-31T12:00:00",
  "source": "https://wisdomhatch.com/akshat-fund2/",
  "total_funds": 5,
  "funds": [
    {
      "name": "Fund Name",
      "description": "Fund description",
      "value": "₹1,00,000",
      "performance": "+15%",
      "link": "https://..."
    }
  ]
}
```

## Files

- `wisdom_hatch_scraper.py` - Main scraper script
- `sync_scheduler.py` - Automated scheduler for periodic syncs
- `requirements.txt` - Python dependencies
- `.env.example` - Environment variables template
- `sync.log` - Scheduler activity log
- `fund_details.json` - Output file with fund details

## Configuration

Edit `sync_scheduler.py` to adjust the sync interval:
```python
SYNC_INTERVAL_HOURS = 6  # Change this value
```

## Troubleshooting

### Selector Errors
If funds aren't being scraped correctly, the HTML selectors may need updating:
1. Inspect the Wisdom Hatch page in your browser (F12)
2. Find the CSS classes/IDs for fund elements
3. Update the selectors in `_extract_fund_data()` method

### Authentication Issues
- Verify your token is valid
- Check if Google login flow is working correctly
- Review logs in `sync.log`

## Notes

- Selenium requires ChromeDriver to be in PATH or installed via webdriver-manager
- The scraper respects site rate limits with appropriate timeouts
- All syncs are timestamped for audit trail
