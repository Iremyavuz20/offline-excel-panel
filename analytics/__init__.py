"""Offline Excel & CSV Analytics Panel - core package.

Module owners (see Team Role Allocation Chart):
    config.py   - Ahmet Talha Akyol   (limits and safety settings)
    loader.py   - Ahmet Talha Akyol   (file reading and schema validation)
    db.py       - Ahmet Talha Akyol   (hardened DuckDB connection and KPI SQL)
    anomaly.py  - Muhammed Fatih Erayman (missing, duplicate, outlier checks)
    export.py   - Muhammed Fatih Erayman (CSV / Excel / report export)
    ui/         - Pelin Savaş (layout) and Diclenaz Erman (filters, charts)
Integration and app.py - İrem Nur Yavuz
"""
