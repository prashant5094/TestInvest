#!/usr/bin/env python3
"""
Automated scheduler for Wisdom Hatch fund details sync
Runs periodic syncs and logs results
"""

import schedule
import time
import logging
import json
from datetime import datetime
from pathlib import Path
from wisdom_hatch_scraper import WisdomHatchScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('sync.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

SYNC_INTERVAL_HOURS = 6  # Sync every 6 hours


def run_sync():
    """Execute the sync operation"""
    logger.info("Starting scheduled sync...")
    try:
        scraper = WisdomHatchScraper()
        scraper.sync()
        logger.info("Sync completed successfully")
    except Exception as e:
        logger.error(f"Sync failed: {e}", exc_info=True)


def get_sync_status() -> dict:
    """Get the status of the last sync"""
    fund_file = Path('fund_details.json')
    if not fund_file.exists():
        return {"status": "never_synced"}

    with open(fund_file) as f:
        data = json.load(f)

    return {
        "status": "success",
        "last_sync": data.get("timestamp"),
        "total_funds": data.get("total_funds"),
    }


def schedule_syncs():
    """Schedule periodic syncs"""
    schedule.every(SYNC_INTERVAL_HOURS).hours.do(run_sync)
    logger.info(f"Scheduler configured: sync every {SYNC_INTERVAL_HOURS} hours")

    # Run initial sync
    run_sync()

    # Keep scheduler running
    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    try:
        schedule_syncs()
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
