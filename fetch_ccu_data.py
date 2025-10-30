"""
Romonitor CCU Data Fetcher
Fetches concurrent user data from RoMonitor API and exports to CSV

Usage:
    python fetch_ccu_data.py              # Fetch all quarters (2020-present)
    python fetch_ccu_data.py --update     # Fetch latest quarter only
    python fetch_ccu_data.py --quarter Q4 2025  # Fetch specific quarter
"""

import requests
import pandas as pd
from datetime import datetime
import time
import argparse
from pathlib import Path

# Configuration
API_BASE_URL = 'https://api.romonitorstats.com/count'
OUTPUT_DIR = Path('data')
TIMEOUT = 30
RETRY_DELAY = 0.5

# Define all quarters from Q1 2020 through Q4 2025
QUARTERS = [
    ('Q1 2020', '2020-01-01', '2020-03-31'),
    ('Q2 2020', '2020-04-01', '2020-06-30'),
    ('Q3 2020', '2020-07-01', '2020-09-30'),
    ('Q4 2020', '2020-10-01', '2020-12-31'),
    ('Q1 2021', '2021-01-01', '2021-03-31'),
    ('Q2 2021', '2021-04-01', '2021-06-30'),
    ('Q3 2021', '2021-07-01', '2021-09-30'),
    ('Q4 2021', '2021-10-01', '2021-12-31'),
    ('Q1 2022', '2022-01-01', '2022-03-31'),
    ('Q2 2022', '2022-04-01', '2022-06-30'),
    ('Q3 2022', '2022-07-01', '2022-09-30'),
    ('Q4 2022', '2022-10-01', '2022-12-31'),
    ('Q1 2023', '2023-01-01', '2023-03-31'),
    ('Q2 2023', '2023-04-01', '2023-06-30'),
    ('Q3 2023', '2023-07-01', '2023-09-30'),
    ('Q4 2023', '2023-10-01', '2023-12-31'),
    ('Q1 2024', '2024-01-01', '2024-03-31'),
    ('Q2 2024', '2024-04-01', '2024-06-30'),
    ('Q3 2024', '2024-07-01', '2024-09-30'),
    ('Q4 2024', '2024-10-01', '2024-12-31'),
    ('Q1 2025', '2025-01-01', '2025-03-31'),
    ('Q2 2025', '2025-04-01', '2025-06-30'),
    ('Q3 2025', '2025-07-01', '2025-09-30'),
    ('Q4 2025', '2025-10-01', '2025-12-31'),
]


def fetch_quarter_data(quarter, start_date, end_date):
    """
    Fetch CCU data for a specific quarter from the RoMonitor API

    Args:
        quarter (str): Quarter label (e.g., 'Q1 2020')
        start_date (str): Start date in YYYY-MM-DD format
        end_date (str): End date in YYYY-MM-DD format

    Returns:
        pd.DataFrame: Daily aggregated CCU data, or None if fetch failed
    """
    print(f"Fetching {quarter} ({start_date} to {end_date})...", end=' ')

    try:
        url = f'{API_BASE_URL}?start={start_date}&end={end_date}'
        response = requests.get(url, timeout=TIMEOUT)

        if response.status_code != 200:
            print(f"ERROR: HTTP {response.status_code}")
            return None

        data = response.json()

        if not data:
            print("WARNING: No data returned (empty response)")
            return None

        # Process half-hourly data to daily averages
        records = []
        for entry in data:
            dt = datetime.fromisoformat(entry['time'].replace('Z', '+00:00'))
            records.append({
                'datetime': dt,
                'date': dt.date(),
                'count': entry['count']
            })

        df = pd.DataFrame(records)

        # Group by date and calculate daily statistics
        daily = df.groupby('date').agg({
            'count': ['mean', 'max', 'min']
        }).reset_index()

        daily.columns = ['Date', 'Avg_CCU', 'Max_CCU', 'Min_CCU']
        daily['Quarter'] = quarter

        print(f"Success ({len(daily)} days)")
        return daily

    except requests.exceptions.Timeout:
        print(f"ERROR: Request timeout")
        return None
    except Exception as e:
        print(f"ERROR: {e}")
        return None


def fetch_all_quarters(quarters_to_fetch=None):
    """
    Fetch CCU data for multiple quarters

    Args:
        quarters_to_fetch (list): List of quarter tuples to fetch.
                                  If None, fetch all defined quarters.

    Returns:
        pd.DataFrame: Combined daily CCU data for all fetched quarters
    """
    if quarters_to_fetch is None:
        quarters_to_fetch = QUARTERS

    all_daily_data = []

    for quarter, start_date, end_date in quarters_to_fetch:
        daily = fetch_quarter_data(quarter, start_date, end_date)

        if daily is not None:
            all_daily_data.append(daily)

        # Be nice to the API
        time.sleep(RETRY_DELAY)

    if not all_daily_data:
        print("ERROR: No data was successfully fetched!")
        return None

    # Combine all quarters
    full_ccu = pd.concat(all_daily_data, ignore_index=True)
    full_ccu['Date'] = pd.to_datetime(full_ccu['Date'])

    # Sort by date
    full_ccu = full_ccu.sort_values('Date').reset_index(drop=True)

    return full_ccu


def save_data(df, output_dir=OUTPUT_DIR):
    """
    Save CCU data to CSV files

    Args:
        df (pd.DataFrame): Daily CCU data
        output_dir (Path): Directory to save files
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save full daily data
    daily_file = output_dir / 'ccu_daily.csv'
    df.to_csv(daily_file, index=False)
    print(f"Saved: {daily_file}")

    # Save quarterly summary
    quarterly = df.groupby('Quarter').agg({
        'Avg_CCU': 'mean',
        'Max_CCU': 'max',
        'Date': ['min', 'max', 'count']
    }).reset_index()

    quarterly_file = output_dir / 'ccu_quarterly_summary.csv'
    quarterly.to_csv(quarterly_file, index=False)
    print(f"Saved: {quarterly_file}")

    # Print summary statistics
    print()
    print("=" * 80)
    print("DATA SUMMARY")
    print("=" * 80)
    print(f"Total days: {len(df)}")
    print(f"Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
    print(f"Quarters: {len(df['Quarter'].unique())}")
    print()
    print("Quarterly Summary:")
    print(quarterly.to_string())
    print()

    return daily_file, quarterly_file


def main():
    parser = argparse.ArgumentParser(
        description='Fetch RoMonitor CCU data from API'
    )
    parser.add_argument(
        '--update',
        action='store_true',
        help='Fetch only the latest complete quarter'
    )
    parser.add_argument(
        '--quarter',
        nargs=2,
        metavar=('Q', 'YEAR'),
        help='Fetch specific quarter (e.g., --quarter Q4 2025)'
    )
    parser.add_argument(
        '--output-dir',
        default='data',
        help='Output directory for CSV files (default: data/)'
    )

    args = parser.parse_args()

    print("=" * 80)
    print("ROMONITOR CCU DATA FETCHER")
    print("=" * 80)
    print()

    # Determine which quarters to fetch
    if args.quarter:
        q_label = f"{args.quarter[0]} {args.quarter[1]}"
        quarters_to_fetch = [q for q in QUARTERS if q[0] == q_label]
        if not quarters_to_fetch:
            print(f"ERROR: Quarter {q_label} not found")
            return
    elif args.update:
        # Fetch only the latest quarter
        quarters_to_fetch = [QUARTERS[-1]]
    else:
        # Fetch all quarters
        quarters_to_fetch = QUARTERS

    # Fetch data
    full_ccu = fetch_all_quarters(quarters_to_fetch)

    if full_ccu is None:
        return

    # Save data
    print()
    print("=" * 80)
    print("SAVING DATA")
    print("=" * 80)
    print()

    save_data(full_ccu, args.output_dir)

    print()
    print("=" * 80)
    print("COMPLETE")
    print("=" * 80)


if __name__ == '__main__':
    main()
