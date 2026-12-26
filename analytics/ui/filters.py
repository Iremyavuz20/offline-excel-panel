"""Sidebar filters. Owner: Diclenaz Erman."""

import pandas as pd
import streamlit as st


def sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Show filter widgets and return the filtered DataFrame.

    TODO (Diclenaz): category, numeric range and date filters.
    """
    st.sidebar.header("Filters")
    st.sidebar.info("Filters coming soon.")
    return df
