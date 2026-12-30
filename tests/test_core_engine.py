"""Unit tests for Ahmet's DuckDB Core & Loader modules (analytics/loader.py, analytics/db.py).

Kept separate from tests/test_smoke.py so the existing smoke suite stays untouched.
"""

from __future__ import annotations

import io

import pandas as pd
import pytest

from analytics import config, db, loader


# ---------------------------------------------------------------------------
# Loader & Schema Validation Tests (analytics/loader.py)
# ---------------------------------------------------------------------------


def test_load_semicolon_csv_with_turkish_characters():
    content = "müşteri;şehir;tutar\nÇağla;Şanlıurfa;1250.5\nİbrahim;Gümüşhane;890.0\n".encode("utf-8-sig")
    df = loader.load_file("satis.csv", content)
    assert list(df.columns) == ["müşteri", "şehir", "tutar"]
    assert df.loc[0, "şehir"] == "Şanlıurfa"
    assert df.loc[1, "müşteri"] == "İbrahim"


def test_load_cp1254_turkish_csv():
    content = "ad;şehir;tutar\nŞule;İzmir;100\nÖmer;Çorum;200\n".encode("cp1254")
    df = loader.load_file("turkish_windows.csv", content)
    assert df.loc[0, "şehir"] == "İzmir"
    assert df.loc[1, "ad"] == "Ömer"


def test_load_xlsx_in_memory():
    src = pd.DataFrame({"ürün": ["Defter", "Kalem"], "tutar_tl": [45.5, 12.0]})
    buf = io.BytesIO()
    src.to_excel(buf, index=False, engine="openpyxl")

    df = loader.load_file("envanter.xlsx", buf.getvalue())
    assert list(df.columns) == ["ürün", "tutar_tl"]
    assert len(df) == 2
    assert df.loc[0, "ürün"] == "Defter"


def test_reject_empty_bytes_and_header_only_csv():
    with pytest.raises(loader.FileValidationError, match="empty"):
        loader.load_file("bos.csv", b"")

    with pytest.raises(loader.FileValidationError, match="no data rows"):
        loader.load_file("only_header.csv", b"a,b,c\n")


def test_reject_oversized_file():
    over_limit = (config.MAX_FILE_SIZE_MB * 1024 * 1024) + 1
    with pytest.raises(loader.FileValidationError, match="larger than"):
        loader.check_file("huge.xlsx", over_limit)


def test_reject_corrupt_xlsx():
    with pytest.raises(loader.FileValidationError, match="Could not read"):
        loader.load_file("broken.xlsx", b"not-a-valid-zip-excel-file")


def test_validate_schema_clean_dataframe_has_no_warnings():
    df = pd.DataFrame(
        {
            "fatura_no": ["F001", "F002"],
            "tarih": pd.to_datetime(["2026-01-10", "2026-01-11"]),
            "tutar_tl": [100.0, 250.5],
        }
    )
    assert loader.validate_schema(df) == []


def test_validate_schema_scenario_c_mixed_types_and_numeric_text():
    df = pd.DataFrame(
        {
            "tutar_str": ["100", "250,50", "hatalı", "1.200,00 TL"],
            "karisik": [10, 20, "metin", 40],
            "sadece_tr_sayi": ["12,50", "45,00", "1.250,75", "80,00"],
        }
    )
    warnings = loader.validate_schema(df)
    joined = "\n".join(warnings)
    assert "tutar_str" in joined and "hatalı" in joined
    assert "karisik" in joined and "metin" in joined
    assert "sadece_tr_sayi" in joined


def test_validate_schema_turkish_dates_as_text():
    df = pd.DataFrame(
        {
            "tarih_temiz": ["01.03.2026", "15.04.2026", "30.05.2026"],
            "tarih_bozuk": ["01.03.2026", "15.04.2026", "geçersiz"],
        }
    )
    warnings = loader.validate_schema(df)
    joined = "\n".join(warnings)
    assert "tarih_temiz" in joined and "dd.mm.yyyy" in joined
    assert "tarih_bozuk" in joined and "geçersiz" in joined


def test_validate_schema_unnamed_duplicate_and_empty_columns():
    df = pd.DataFrame(
        [[1, 2, 3, None], [4, 5, 6, None]],
        columns=["Unnamed: 0", "tutar", "tutar", "bos_sutun"],
    )
    warnings = loader.validate_schema(df)
    joined = "\n".join(warnings)
    assert "no header name" in joined
    assert "Duplicate column" in joined and "tutar" in joined
    assert "bos_sutun" in joined and "completely empty" in joined


def test_schema_preview_counts():
    df = pd.DataFrame({"ad": ["Ali", None], "tutar": [10.0, 20.0]})
    preview = loader.schema_preview(df)
    assert list(preview.columns) == ["column", "dtype", "non_null", "null_count"]
    ad_row = preview.loc[preview["column"] == "ad"].iloc[0]
    assert ad_row["non_null"] == 1
    assert ad_row["null_count"] == 1


# ---------------------------------------------------------------------------
# Hardened DuckDB & Vectorized KPI Tests (analytics/db.py)
# ---------------------------------------------------------------------------


def test_security_status_enforces_hardening():
    con = db.create_connection(pd.DataFrame({"x": [1, 2, 3]}))
    try:
        status = db.get_security_status(con)
        assert status["enable_external_access"] == "false"
        assert status["lock_configuration"] == "true"
        assert status["autoinstall_known_extensions"] == "false"
        assert status["autoload_known_extensions"] == "false"
        assert int(status["threads"]) == config.DUCKDB_THREADS
    finally:
        con.close()


def test_duckdb_blocks_extension_install_and_disk_reads():
    con = db.create_connection(pd.DataFrame({"x": [1]}))
    try:
        with pytest.raises(Exception):
            con.execute("INSTALL excel")
        with pytest.raises(Exception):
            con.execute("SELECT * FROM read_csv('README.md')").fetchall()
    finally:
        con.close()


def test_quote_identifier_and_validate_column_name():
    con = db.create_connection(pd.DataFrame({'tutar "TL"': [10, 20], "şehir": ["İzmir", "Van"]}))
    try:
        quoted = db.validate_column_name(con, 'tutar "TL"')
        assert quoted == '"tutar ""TL"""'
        assert db.validate_column_name(con, "şehir") == '"şehir"'
        with pytest.raises(ValueError, match="Unknown column"):
            db.validate_column_name(con, "x; DROP TABLE data;--")
    finally:
        con.close()


def test_numeric_kpis_vectorized_values():
    df = pd.DataFrame(
        {
            "şehir": ["Ankara", "İzmir", "Bursa", "Van"],
            "tutar_tl": [10.0, 20.0, 30.0, None],
            "adet": [1, 2, 3, 4],
        }
    )
    con = db.create_connection(df)
    try:
        kpis = db.numeric_kpis(con)
        assert list(kpis.columns) == db.NUMERIC_KPI_COLUMNS
        assert set(kpis["column"]) == {"tutar_tl", "adet"}

        tutar = kpis.loc[kpis["column"] == "tutar_tl"].iloc[0]
        assert tutar["non_null_count"] == 3
        assert tutar["null_count"] == 1
        assert tutar["sum"] == pytest.approx(60.0)
        assert tutar["mean"] == pytest.approx(20.0)
        assert tutar["median"] == pytest.approx(20.0)
        assert tutar["min"] == pytest.approx(10.0)
        assert tutar["max"] == pytest.approx(30.0)

        adet = kpis.loc[kpis["column"] == "adet"].iloc[0]
        assert adet["non_null_count"] == 4
        assert adet["null_count"] == 0
        assert adet["sum"] == pytest.approx(10.0)
        assert adet["median"] == pytest.approx(2.5)
    finally:
        con.close()


def test_numeric_kpis_without_numeric_columns():
    con = db.create_connection(pd.DataFrame({"ad": ["Ali", "Ayşe"]}))
    try:
        kpis = db.numeric_kpis(con)
        assert kpis.empty
        assert list(kpis.columns) == db.NUMERIC_KPI_COLUMNS
    finally:
        con.close()


def test_summary_kpis_totals():
    df = pd.DataFrame({"ad": ["Ali", None, "Can"], "tutar": [100.0, 200.0, None]})
    con = db.create_connection(df)
    try:
        summary = db.summary_kpis(con)
        assert summary["rows"] == 3
        assert summary["columns"] == 2
        assert summary["total_nulls"] == 2
        assert summary["numeric_columns"] == ["tutar"]
        assert len(summary["numeric_summary"]) == 1
    finally:
        con.close()


def test_create_connection_rejects_non_dataframe():
    with pytest.raises(TypeError):
        db.create_connection([1, 2, 3])  # type: ignore[arg-type]
