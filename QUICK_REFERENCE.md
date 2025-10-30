# RoMonitor Fetch - Quick Reference

## Installation

```bash
cd romonitor-fetch
pip install -r requirements.txt
```

## Commands

```bash
# Fetch all quarters (Q1 2020 - Q4 2025)
python fetch_ccu_data.py

# Fetch latest quarter only (~1-2 seconds)
python fetch_ccu_data.py --update

# Fetch specific quarter
python fetch_ccu_data.py --quarter Q4 2025

# Custom output directory
python fetch_ccu_data.py --output-dir /path/to/output

# Help
python fetch_ccu_data.py --help
```

## Output Files

**`data/ccu_daily.csv`**
| Date | Avg_CCU | Max_CCU | Min_CCU | Quarter |
|------|---------|---------|---------|---------|
| 2025-10-29 | 10,684,974 | 11,826,616 | 9,832,424 | Q4 2025 |

**`data/ccu_quarterly_summary.csv`**
| Quarter | Avg_CCU | Max_CCU | Date Min | Date Max | Count |
|---------|---------|---------|----------|----------|-------|
| Q3 2025 | 14,046,166 | 19,513,814 | 2025-07-01 | 2025-09-30 | 92 |

## Common Workflows

### Weekly Update
```bash
# Run every Monday at 9 AM
python fetch_ccu_data.py --update
```

### Monthly Full Refresh
```bash
# Run on 1st of each month
python fetch_ccu_data.py
```

### Load for Analysis
```python
import pandas as pd

ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Filter to October 2025
oct = ccu[(ccu['Date'].dt.year == 2025) & (ccu['Date'].dt.month == 10)]

# YoY comparison
oct_2024 = ccu[(ccu['Date'].dt.year == 2024) & (ccu['Date'].dt.month == 10)]
oct_2025 = ccu[(ccu['Date'].dt.year == 2025) & (ccu['Date'].dt.month == 10)]

growth = (oct_2025['Avg_CCU'].mean() - oct_2024['Avg_CCU'].mean()) / oct_2024['Avg_CCU'].mean() * 100
print(f"October YoY Growth: {growth:.1f}%")
```

## Scheduling

### Windows (Task Scheduler)
1. Create basic task
2. Trigger: Daily at 9:00 AM
3. Action: `python C:\path\to\fetch_ccu_data.py --update`

### Linux/Mac (Cron)
```bash
# Daily at 9 AM
0 9 * * * cd /path/to/romonitor-fetch && python fetch_ccu_data.py --update
```

## Supported Quarters

| 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|------|------|------|------|------|------|
| Q1-Q4 | Q1-Q4 | Q1-Q4 | Q1-Q4 | Q1-Q4 | Q1-Q4 |

Add new quarters by editing `QUARTERS` list in `fetch_ccu_data.py`

## Performance

| Task | Time |
|------|------|
| Fetch 1 quarter | 1-2s |
| Fetch all 24 quarters | 30-40s |
| Daily update | 1-2s |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Timeout | Increase `TIMEOUT` in script |
| No data | Check if quarter exists or API is accessible |
| Permission error | Check directory permissions |
| Import error | Run `pip install -r requirements.txt` |

## File Descriptions

| File | Purpose |
|------|---------|
| `fetch_ccu_data.py` | Main script |
| `README.md` | Full documentation |
| `USAGE_EXAMPLES.md` | Integration examples |
| `PROJECT_SUMMARY.md` | Architecture & design |
| `QUICK_REFERENCE.md` | This cheat sheet |
| `requirements.txt` | Dependencies |
| `.gitignore` | Git configuration |

## Configuration

Edit top of `fetch_ccu_data.py`:

```python
API_BASE_URL = 'https://api.romonitorstats.com/count'  # API endpoint
OUTPUT_DIR = Path('data')  # Output directory
TIMEOUT = 30  # Request timeout (seconds)
RETRY_DELAY = 0.5  # Delay between requests (seconds)
QUARTERS = [...]  # List of quarters to fetch
```

## Integration

```python
# Pandas
import pandas as pd
ccu = pd.read_csv('data/ccu_daily.csv')

# Excel
ccu.to_excel('analysis.xlsx')

# SQLite
import sqlite3
conn = sqlite3.connect('ccu.db')
ccu.to_sql('ccu_daily', conn)

# Numpy
import numpy as np
avg = np.mean(ccu['Avg_CCU'])
```

## API Endpoint

**URL:** `https://api.romonitorstats.com/count`

**Parameters:**
- `start`: YYYY-MM-DD
- `end`: YYYY-MM-DD

**Response:**
```json
[
  {"time": "2025-10-29T00:00:00Z", "count": 12571336},
  ...
]
```

## Support Files

- **README.md** - Full documentation (189 lines)
- **USAGE_EXAMPLES.md** - Integration examples (309 lines)
- **PROJECT_SUMMARY.md** - Architecture (varies)

Read these for detailed information on specific topics.

---

**Last Updated:** Oct 30, 2025
**Version:** 1.0
**Status:** Production Ready
