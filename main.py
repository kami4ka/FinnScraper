#!/usr/bin/env python3
"""
Finn.no Scraper - CLI entry point.

Scrapes car listings from Finn.no using ScrapingAnt API.
"""

import argparse
import os
import sys
from datetime import datetime

from config import (
    DEFAULT_DELAY,
    DEFAULT_PAGES,
    OUTPUT_DIR,
    DEFAULT_OUTPUT_FILE
)
from scraper import FinnScraper


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Scrape Finn.no car listings",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                          Scrape car listings
  python main.py -p 3                     Scrape 3 pages
  python main.py --json                   Export to JSON
  python main.py --min-price 100000       Filter by minimum price
  python main.py --fuel-type Diesel       Filter by fuel type
        """
    )

    parser.add_argument(
        "-p", "--pages",
        type=int,
        default=DEFAULT_PAGES,
        help=f"Maximum pages to scrape (default: {DEFAULT_PAGES})"
    )

    parser.add_argument(
        "-d", "--delay",
        type=float,
        default=DEFAULT_DELAY,
        help=f"Delay between requests in seconds (default: {DEFAULT_DELAY})"
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        default="",
        help="Output filename (without extension)"
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Also export to JSON format"
    )

    parser.add_argument(
        "--min-price",
        type=int,
        default=None,
        help="Minimum price filter (in NOK)"
    )

    parser.add_argument(
        "--max-price",
        type=int,
        default=None,
        help="Maximum price filter (in NOK)"
    )

    parser.add_argument(
        "--min-year",
        type=int,
        default=None,
        help="Minimum registration year filter"
    )

    parser.add_argument(
        "--max-year",
        type=int,
        default=None,
        help="Maximum registration year filter"
    )

    parser.add_argument(
        "--fuel-type",
        type=str,
        choices=["Bensin", "Diesel", "El", "Hybrid"],
        default=None,
        help="Fuel type filter (Norwegian: Bensin, Diesel, El, Hybrid)"
    )

    parser.add_argument(
        "--api-key",
        type=str,
        default=os.environ.get("SCRAPINGANT_API_KEY", ""),
        help="ScrapingAnt API key (or use SCRAPINGANT_API_KEY env var)"
    )

    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()

    # Validate API key
    if not args.api_key:
        print("Error: ScrapingAnt API key is required.")
        print("Set SCRAPINGANT_API_KEY environment variable or use --api-key")
        return 1

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Initialize scraper
    scraper = FinnScraper(
        api_key=args.api_key,
        delay=args.delay
    )

    print(f"\nFinn.no Scraper")
    print("=" * 50)
    print(f"Max pages: {args.pages}")
    if args.min_price:
        print(f"Min price: {args.min_price} NOK")
    if args.max_price:
        print(f"Max price: {args.max_price} NOK")
    if args.min_year:
        print(f"Min year: {args.min_year}")
    if args.max_year:
        print(f"Max year: {args.max_year}")
    if args.fuel_type:
        print(f"Fuel type: {args.fuel_type}")
    print("=" * 50)

    # Scrape listings
    total = scraper.scrape(
        max_pages=args.pages,
        min_price=args.min_price,
        max_price=args.max_price,
        min_year=args.min_year,
        max_year=args.max_year,
        fuel_type=args.fuel_type
    )

    print(f"\n{'=' * 50}")
    print(f"Total listings scraped: {total}")

    if total == 0:
        print("No listings found.")
        return 0

    # Generate output filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if args.output:
        base_name = args.output
    else:
        base_name = f"{DEFAULT_OUTPUT_FILE}_{timestamp}"

    # Export results
    csv_path = os.path.join(OUTPUT_DIR, f"{base_name}.csv")
    scraper.export_csv(csv_path)
    print(f"Results exported to: {csv_path}")

    if args.json:
        json_path = os.path.join(OUTPUT_DIR, f"{base_name}.json")
        scraper.export_json(json_path)
        print(f"JSON exported to: {json_path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
