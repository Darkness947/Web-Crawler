import argparse
import sys
import os
from crawler_engine.crawler import CrawlerEngine
from crawler_engine.logging_config import setup_logging
import logging

def main():
    parser = argparse.ArgumentParser(description="Vigilante Web Crawler 2.0")
    
    parser.add_argument("url", help="The starting URL")
    parser.add_argument("--depth", type=int, default=2, help="Depth of crawl (default: 2)")
    parser.add_argument("--delay", type=float, default=1.0, help="Delay between requests in seconds")
    parser.add_argument("--db", default="data.db", help="Database file name")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose debug logging")

    args = parser.parse_args()

    # Setup Logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(log_level, log_file="crawler.log")

    # Initialize and run
    try:
        bot = CrawlerEngine(
            start_url=args.url, 
            max_depth=args.depth, 
            db_path=args.db, 
            delay=args.delay
        )
        bot.run()
    except Exception as e:
        logging.critical(f"Failed to start crawler: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()