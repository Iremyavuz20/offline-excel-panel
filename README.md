# Offline Excel & CSV Analytics Panel

CCE401 course project (Phase 4 prototype). A local Streamlit + DuckDB panel that opens large Excel/CSV files, finds data quality problems and exports clean summaries, **without sending any data over the internet**.

## Quick start

```bash
git clone https://github.com/Iremyavuz20/offline-excel-panel.git
cd offline-excel-panel
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
python data/samples/generate_sample.py
streamlit run app.py
```

The app opens at http://localhost:8501. Upload `data/samples/sample_sales.xlsx` to try it.

Run the tests with `pytest`.

## Project structure

| Path | What it does | Owner |
| --- | --- | --- |
| `app.py` | Connects all modules into one app | İrem Nur Yavuz |
| `analytics/config.py` | Shared limits and settings | Ahmet Talha Akyol |
| `analytics/loader.py` | Reads .xlsx / .csv, schema checks | Ahmet Talha Akyol |
| `analytics/db.py` | Hardened DuckDB connection, KPI SQL | Ahmet Talha Akyol |
| `analytics/anomaly.py` | Missing, duplicate and outlier checks | Muhammed Fatih Erayman |
| `analytics/export.py` | CSV / Excel / report export | Muhammed Fatih Erayman |
| `analytics/ui/layout.py` | Page layout, KPI cards | Pelin Savaş |
| `analytics/ui/filters.py`, `charts.py` | Filters and charts | Diclenaz Erman |
| `tests/` | Automated tests | Fatmanur Durak |
| `data/samples/` | Synthetic test data only | Fatmanur Durak |
| `docs/` | Technical documentation, KVKK notes | Muhammed Cavit Demirtaş |

`TODO (name)` comments in the code mark the parts each person will build. Keep the function names and inputs as they are, because `app.py` already calls them.

## Offline and privacy rules

1. **Excel is read with pandas, not DuckDB's `read_xlsx()`.** DuckDB downloads its Excel extension from the internet on first use, which fails offline. We tested this on 25 Dec 2026.
2. **DuckDB is locked down** in `analytics/db.py`: in-memory only, memory and thread limits, `enable_external_access = false`, `lock_configuration = true`. Tests in `tests/test_smoke.py` check this.
3. **Streamlit telemetry is off** and the app only listens on `localhost` (`.streamlit/config.toml`).
4. **No real data in Git.** `.gitignore` blocks all `.xlsx` and `.csv` files except synthetic files in `data/samples/`.
5. **Users never type SQL.** Only our own queries run.

## Team workflow

See [GIT_REHBERI.md](GIT_REHBERI.md). All discussion happens on MS Teams.
