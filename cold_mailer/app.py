import os
import logging

from .bulk_mailer import excel_mailer


def main():
    # Configure logging level from environment variable (default: INFO)
    log_level = os.getenv("COLD_MAILER_LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    log = logging.getLogger(__name__)


    # Run the Excel-based mailer
    try:
        excel_mailer()
    except Exception as e:
        log.exception("Fatal error running excel_mailer: %s", e)
        raise SystemExit(1)
