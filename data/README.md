# Data

The notebook expects `data/DGS10.csv` in this directory. The file is not committed; recreate it with:

```bash
python scripts/download_dgs10.py
```

## Source

DGS10: market yield on US Treasury securities at 10-year constant maturity, percent per annum, daily. Source: Board of Governors of the Federal Reserve System (H.15), retrieved via FRED, Federal Reserve Bank of St. Louis: https://fred.stlouisfed.org/series/DGS10

Please cite FRED and the Board of Governors when reusing the data, and check FRED's terms of use for redistribution: https://fred.stlouisfed.org/legal/terms_of_use.html

## Schema

| Column | Type | Notes |
|---|---|---|
| `DATE` | date, `M/D/YY` | Business days, ascending |
| `IR` | float or `.` | Yield in percent; `.` is FRED's missing-value marker and is dropped by the notebook |

## Sample used for the stored results

- Window: 2007-03-06 to 2024-09-05 (the download script's defaults)
- Raw rows: 4,568, of which 186 have `IR = .`
- After dropping missing values: 4,382 rows (3,461 pre-2021 training, 921 from 2021 test)
- First rows:

```
DATE,IR
3/6/07,4.53
3/7/07,4.5
3/8/07,4.51
3/9/07,4.59
```

Downloading a wider window, or a later vintage of the series if FRED revises history, will change the sample and the results relative to the README table.
