# RoMonitor Fetcher - Usage Examples

## Common Workflows

### 1. Initial Setup: Fetch All Historical Data

First time setup - get all data from 2020-present:

```bash
python fetch_ccu_data.py
```

This will:
- Fetch 24 quarters of data
- Create `data/` directory
- Save `data/ccu_daily.csv` (1,972+ rows)
- Save `data/ccu_quarterly_summary.csv` (24 rows)
- Take ~30-40 seconds

### 2. Weekly Update: Just Get Latest Data

Every week, fetch only the most recent complete quarter:

```bash
python fetch_ccu_data.py --update
```

This will:
- Fetch only the latest quarter
- Take ~1-2 seconds
- Can be scheduled weekly

### 3. Monthly Consolidation: Full Refresh

At month-end, refresh the entire dataset:

```bash
python fetch_ccu_data.py --output-dir data/
```

### 4. Fetch Specific Quarter

Need just October 2025 data?

```bash
python fetch_ccu_data.py --quarter Q4 2025
```

### 5. Scheduled Daily Updates

Create a batch file (Windows) to run daily:

**`update_ccu.bat`:**
```batch
@echo off
cd C:\Users\ClayGriffin\OneDrive - MoffettNathanson LLC\Video Games - MN-Media and Internet Team - Video Games\Python\romonitor-fetch
python fetch_ccu_data.py --update
```

Then schedule with Windows Task Scheduler to run daily at 9 AM.

---

## Integration with Analysis

### Load into Pandas

```python
import pandas as pd

# Load daily data
ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Filter to October 2025
oct = ccu[(ccu['Date'].dt.year == 2025) & (ccu['Date'].dt.month == 10)]

print(f"October 2025 Average CCU: {oct['Avg_CCU'].mean():,.0f}")
print(f"October 2025 Peak CCU: {oct['Max_CCU'].max():,.0f}")
```

### YoY Comparison

```python
import pandas as pd

ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Compare October 2024 vs October 2025
oct_2024 = ccu[(ccu['Date'].dt.year == 2024) & (ccu['Date'].dt.month == 10)]
oct_2025 = ccu[(ccu['Date'].dt.year == 2025) & (ccu['Date'].dt.month == 10)]

avg_2024 = oct_2024['Avg_CCU'].mean()
avg_2025 = oct_2025['Avg_CCU'].mean()

growth = (avg_2025 - avg_2024) / avg_2024 * 100

print(f"Oct 2024 Avg: {avg_2024:,.0f}")
print(f"Oct 2025 Avg: {avg_2025:,.0f}")
print(f"YoY Growth: {growth:.1f}%")
```

### Quarterly Aggregation

```python
ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Get quarterly stats
ccu['Quarter'] = ccu['Date'].dt.to_period('Q')
quarterly = ccu.groupby('Quarter').agg({
    'Avg_CCU': 'mean',
    'Max_CCU': 'max',
    'Min_CCU': 'min',
    'Date': 'count'
}).rename(columns={'Date': 'Days'})

print(quarterly)
```

### Export for Excel

```python
import pandas as pd

ccu = pd.read_csv('data/ccu_daily.csv')

# Create Excel file with multiple sheets
with pd.ExcelWriter('ccu_analysis.xlsx') as writer:
    ccu.to_excel(writer, sheet_name='Daily', index=False)

    # Add quarterly summary
    quarterly = ccu.groupby('Quarter').agg({
        'Avg_CCU': 'mean',
        'Max_CCU': 'max'
    })
    quarterly.to_excel(writer, sheet_name='Quarterly')
```

---

## Monitoring & Alerting

### Check Latest Data

```python
import pandas as pd

ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

latest = ccu.iloc[-1]
print(f"Latest: {latest['Date'].date()} - {latest['Avg_CCU']:,.0f} avg CCU")
```

### Growth Monitoring

```python
import pandas as pd

ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Compare last week to same week last year
last_week = ccu[ccu['Date'] > ccu['Date'].max() - pd.Timedelta(days=7)]
year_ago = ccu[(ccu['Date'] > ccu['Date'].max() - pd.Timedelta(days=365+7)) &
               (ccu['Date'] < ccu['Date'].max() - pd.Timedelta(days=365))]

growth = (last_week['Avg_CCU'].mean() - year_ago['Avg_CCU'].mean()) / year_ago['Avg_CCU'].mean() * 100

print(f"Last week YoY growth: {growth:.1f}%")

# Alert if growth < 0%
if growth < 0:
    print("WARNING: Negative YoY growth!")
```

---

## Database Integration

### Load into SQLite

```python
import pandas as pd
import sqlite3

ccu = pd.read_csv('data/ccu_daily.csv')
ccu['Date'] = pd.to_datetime(ccu['Date'])

# Create/update SQLite database
conn = sqlite3.connect('ccu_data.db')
ccu.to_sql('ccu_daily', conn, if_exists='replace', index=False)
conn.close()

print("Data loaded into ccu_data.db")
```

### Query from Database

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('ccu_data.db')

# Get October 2025 data
oct = pd.read_sql("""
    SELECT * FROM ccu_daily
    WHERE strftime('%Y-%m', Date) = '2025-10'
    ORDER BY Date
""", conn)

print(f"October 2025: {oct['Avg_CCU'].mean():,.0f} avg CCU")
```

---

## Troubleshooting

### Script hangs or times out

Increase timeout in the script (default 30 seconds):

```python
TIMEOUT = 60  # 60 seconds
```

### Missing data for a quarter

Some quarters might not have complete data. Check the output:

```
Q3 2025 (2025-07-01 to 2025-09-30)... WARNING: No data returned
```

### Want to skip certain quarters

Edit the `QUARTERS` list in the script to remove unwanted quarters.

### Need data in different format

Change the CSV export to JSON:

```python
# In save_data() function:
df.to_json('data/ccu_daily.json', orient='records', date_format='iso')
```

---

## Scheduling with Cron (Linux/Mac)

Add to crontab:

```bash
# Update CCU data daily at 9 AM
0 9 * * * /usr/bin/python3 /path/to/fetch_ccu_data.py --update

# Full refresh weekly on Monday at 8 AM
0 8 * * 1 /usr/bin/python3 /path/to/fetch_ccu_data.py
```

---

## Scheduling with Task Scheduler (Windows)

1. Open Task Scheduler
2. Create Basic Task
3. Name: "Update RoMonitor CCU Data"
4. Trigger: Daily at 9:00 AM
5. Action: Start a program
   - Program: `C:\Python312\python.exe`
   - Arguments: `fetch_ccu_data.py --update`
   - Start in: `C:\path\to\romonitor-fetch\`

---

## Performance Tips

### If script is slow:

1. **Increase retry delay** (be nicer to API):
   ```python
   RETRY_DELAY = 1.0  # Wait 1 second between requests
   ```

2. **Fetch only needed quarters**:
   ```bash
   python fetch_ccu_data.py --quarter Q4 2025
   ```

3. **Use --update for daily runs**:
   ```bash
   python fetch_ccu_data.py --update  # Only 1-2 seconds
   ```

### If analyzing large datasets:

Use dask for parallel processing:

```python
import dask.dataframe as dd

# Use dask for large CSV
ccu = dd.read_csv('data/ccu_daily.csv')
result = ccu.groupby('Quarter')['Avg_CCU'].mean().compute()
```
