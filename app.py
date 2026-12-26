"""Main Streamlit app. Integration owner: İrem Nur Yavuz.

Run with:  streamlit run app.py
This file only connects the modules. Put new logic inside analytics/, not here.
"""

import streamlit as st

from analytics import anomaly, db, export, loader
from analytics.ui import charts, filters, layout

st.set_page_config(page_title="Offline Analytics Panel", layout="wide")


@st.cache_data(show_spinner="Reading file...")
def cached_load(file_name: str, content: bytes):
    return loader.load_file(file_name, content)


def main() -> None:
    layout.page_header()

    uploaded = st.file_uploader("Upload an Excel (.xlsx) or CSV file", type=["xlsx", "csv"])
    if uploaded is None:
        st.info("Upload a file to start. Use only synthetic or anonymised data.")
        return

    try:
        df = cached_load(uploaded.name, uploaded.getvalue())
    except loader.FileValidationError as err:
        st.error(str(err))
        return

    for warning in loader.validate_schema(df):
        st.warning(warning)

    filtered = filters.sidebar_filters(df)
    con = db.create_connection(filtered)

    layout.kpi_cards(db.basic_kpis(con))

    tab_data, tab_quality, tab_charts = st.tabs(["Data", "Data quality", "Charts"])
    with tab_data:
        st.dataframe(filtered.head(1000), width="stretch")
        st.download_button(
            "Download filtered data (CSV)",
            data=export.to_csv_bytes(filtered),
            file_name="filtered_data.csv",
            mime="text/csv",
        )
    with tab_quality:
        st.subheader("Missing values")
        st.dataframe(anomaly.find_missing(con), width="stretch")
        st.subheader("Duplicate rows")
        st.dataframe(anomaly.find_duplicates(con), width="stretch")
    with tab_charts:
        charts.show_charts(filtered)

    con.close()


main()
