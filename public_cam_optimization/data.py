"""Data loading helpers for the media-selection model.

Loads the media variables (media type, people reached, unit cost, perception
quality) from a user-supplied CSV or Excel file so the variable values can be
edited without touching the code.
"""
from typing import Optional, Union
from pathlib import Path
import pandas as pd

# Maps common header variants (including the xlsm labels) to canonical names.
COLUMN_ALIASES = {
    "media type": "media_type",
    "media_type": "media_type",
    "media": "media_type",
    "people potentially reached": "people_reached",
    "people_reached": "people_reached",
    "potential people reached": "people_reached",
    "reach": "people_reached",
    "unit cost": "unit_cost",
    "unit_cost": "unit_cost",
    "cost": "unit_cost",
    "perception quality": "perception_quality",
    "perception_quality": "perception_quality",
    "quality": "perception_quality",
}

CANONICAL_COLUMNS = ["media_type", "people_reached", "unit_cost", "perception_quality"]


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename incoming columns to canonical names using COLUMN_ALIASES."""
    rename = {}
    for col in df.columns:
        key = str(col).strip().lower()
        if key in COLUMN_ALIASES:
            rename[col] = COLUMN_ALIASES[key]
    df = df.rename(columns=rename)
    keep = [c for c in CANONICAL_COLUMNS if c in df.columns]
    return df[keep] if keep else df


def load_media_data(source: Union[str, Path], sheet_name: Optional[Union[str, int]] = 0) -> pd.DataFrame:
    """Load media variables from a CSV or Excel file.

    Args:
        source: path to a .csv, .xlsx or .xlsm file (or a file-like object).
        sheet_name: worksheet to read when the source is an Excel file.

    Returns:
        DataFrame with canonical columns: media_type, people_reached,
        unit_cost, perception_quality.
    """
    name = getattr(source, "name", str(source)).lower()
    if name.endswith((".xlsx", ".xlsm", ".xls")):
        df = pd.read_excel(source, sheet_name=sheet_name)
    else:
        df = pd.read_csv(source)
    df = _normalise_columns(df)
    # Drop rows without a media type and coerce numeric columns.
    if "media_type" in df.columns:
        df = df[df["media_type"].notna()]
    for col in ["people_reached", "unit_cost", "perception_quality"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=[c for c in CANONICAL_COLUMNS if c in df.columns]).reset_index(drop=True)
