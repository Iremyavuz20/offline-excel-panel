"""Basic checks that the skeleton works. Owner of the full test suite: Fatmanur Durak.

Run:  pytest
"""

import pandas as pd
import pytest

from analytics import db, loader


def test_csv_with_turkish_characters():
    content = "ad,şehir,tutar\nŞule,İzmir,10\nÖmer,Çorum,20\n".encode("utf-8-sig")
    df = loader.load_file("test.csv", content)
    assert list(df.columns) == ["ad", "şehir", "tutar"]
    assert df.loc[0, "şehir"] == "İzmir"


def test_wrong_file_type_is_rejected():
    with pytest.raises(loader.FileValidationError):
        loader.load_file("notes.txt", b"hello")


def test_kpis_count_rows_and_columns():
    con = db.create_connection(pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]}))
    assert db.basic_kpis(con) == {"rows": 3, "columns": 2}


def test_duckdb_cannot_read_files_from_disk():
    con = db.create_connection(pd.DataFrame({"a": [1]}))
    with pytest.raises(Exception, match="disabled"):
        con.execute("SELECT * FROM read_csv('README.md')").fetchall()


def test_security_settings_cannot_be_turned_back_on():
    con = db.create_connection(pd.DataFrame({"a": [1]}))
    with pytest.raises(Exception):
        con.execute("SET enable_external_access = true")
