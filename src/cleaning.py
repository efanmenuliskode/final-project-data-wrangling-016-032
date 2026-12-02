"""Reusable data cleaning functions for the Spotify Songs wrangling pipeline (Task C)."""

from __future__ import annotations

from pathlib import Path
import re
import numpy as np
import pandas as pd

DEFAULT_DATA_URL = (
    "https://raw.githubusercontent.com/neni1705/FinalProject_DataWrangling-DS-ITS/"
    "refs/heads/main/Dataset/Spotify%20Genre%20dataset/spotify_songs.csv"
)

TEXT_METADATA_COLS = [
    "track_name",
    "track_artist",
    "track_album_name",
    "playlist_name",
    "playlist_genre",
    "playlist_subgenre",
]

CATEGORY_LOWER_COLS = ["playlist_genre", "playlist_subgenre"]

INVISIBLE_UNICODE_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\ufeff]")
MULTI_SPACE_RE = re.compile(r"\s+")


def load_raw_spotify(
    local_path: str | Path = "spotify_songs.csv",
    fallback_url: str = DEFAULT_DATA_URL,
) -> pd.DataFrame:
    """Load the raw Spotify dataset without modifying the source file."""
    path = Path(local_path)
    if path.exists():
        return pd.read_csv(path)
    alt_path = Path("data/raw/spotify_songs.csv")
    if alt_path.exists():
        return pd.read_csv(alt_path)
    return pd.read_csv(fallback_url)


def normalize_text_series(series: pd.Series, lowercase: bool = False) -> pd.Series:
    """Strip invisible Unicode format characters and collapse whitespace while preserving NaN."""
    mask = series.isna()
    cleaned = (
        series.astype(str)
        .str.replace(INVISIBLE_UNICODE_RE, "", regex=True)
        .str.replace(MULTI_SPACE_RE, " ", regex=True)
        .str.strip()
    )
    if lowercase:
        cleaned = cleaned.str.lower()
    return cleaned.where(~mask, np.nan)


def clean_text_metadata(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize whitespace and formatting across text and categorical columns."""
    out = df.copy()
    for col in TEXT_METADATA_COLS:
        if col in out.columns:
            out[col] = normalize_text_series(
                out[col], lowercase=(col in CATEGORY_LOWER_COLS)
            )
    return out


def handle_missing_metadata(
    df: pd.DataFrame, strategy: str = "drop"
) -> pd.DataFrame:
    """Handle missing track_name/track_artist/track_album_name records.

    Parameters
    ----------
    strategy : {'drop', 'placeholder'}
        'drop' removes rows with missing core text metadata (recommended, 0.015% of rows).
        'placeholder' fills missing text with explicit 'Unknown ...' labels and adds a flag.
    """
    out = df.copy()
    missing_cols = ["track_name", "track_artist", "track_album_name"]
    missing_mask = out[missing_cols].isna().any(axis=1)

    if strategy == "drop":
        return out.loc[~missing_mask].reset_index(drop=True)
    if strategy == "placeholder":
        out["is_missing_metadata"] = missing_mask
        placeholders = {
            "track_name": "Unknown Track",
            "track_artist": "Unknown Artist",
            "track_album_name": "Unknown Album",
        }
        for col, label in placeholders.items():
            out[col] = out[col].fillna(label)
        return out
    raise ValueError(f"Unknown missing-metadata strategy: {strategy}")


def resolve_within_playlist_duplicates(
    df: pd.DataFrame, strategy: str = "keep_first"
) -> pd.DataFrame:
    """Resolve duplicate (track_id, playlist_id) pairs caused by multi-subgenre scraping.

    Parameters
    ----------
    strategy : {'keep_first', 'retain_all'}
        'keep_first' drops duplicate (track_id, playlist_id) entries while recording
        all subgenres associated with that (track_id, playlist_id) pair.
        'retain_all' preserves all rows and adds a duplicate indicator flag.
    """
    out = df.copy()
    dup_mask = out.duplicated(subset=["track_id", "playlist_id"], keep="first")

    if strategy == "retain_all":
        out["is_within_playlist_dup"] = out.duplicated(
            subset=["track_id", "playlist_id"], keep=False
        )
        return out

    if strategy == "keep_first":
        subgenre_agg = (
            out.groupby(["track_id", "playlist_id"], sort=False)["playlist_subgenre"]
            .agg(lambda s: ", ".join(dict.fromkeys(s.dropna().astype(str))))
            .rename("playlist_subgenres_in_entry")
        )
        dedup = out.loc[~dup_mask].copy()
        dedup = dedup.merge(
            subgenre_agg, on=["track_id", "playlist_id"], how="left"
        )
        return dedup.reset_index(drop=True)

    raise ValueError(f"Unknown duplicate resolution strategy: {strategy}")


def parse_release_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Parse mixed-granularity track_album_release_date strings without fabricating day precision."""
    out = df.copy()
    date_str = out["track_album_release_date"].astype(str).str.strip()
    date_len = date_str.str.len()

    out["release_date_precision"] = np.select(
        [date_len == 10, date_len == 7, date_len == 4],
        ["day", "month", "year"],
        default="other",
    )

    out["release_year"] = pd.to_numeric(
        date_str.str.slice(0, 4), errors="coerce"
    ).astype("Int64")

    month_raw = date_str.str.slice(5, 7).where(date_len >= 7)
    out["release_month"] = pd.to_numeric(month_raw, errors="coerce").astype("Int64")

    day_raw = date_str.str.slice(8, 10).where(date_len == 10)
    out["release_day"] = pd.to_numeric(day_raw, errors="coerce").astype("Int64")

    out["release_date_parsed"] = pd.to_datetime(
        date_str.where(date_len == 10), format="%Y-%m-%d", errors="coerce"
    )

    decade_num = (out["release_year"] // 10) * 10
    out["release_decade"] = (
        decade_num.astype("Int64").astype(str) + "s"
    ).where(out["release_year"].notna(), pd.NA)

    return out


def treat_invalid_and_outlier_flags(
    df: pd.DataFrame,
    tempo_strategy: str = "nan",
    loudness_strategy: str = "flag",
) -> pd.DataFrame:
    """Flag invalid values/outliers and apply configured treatments for tempo and loudness."""
    out = df.copy()

    out["is_invalid_tempo"] = out["tempo"] <= 0
    out["is_loudness_above_0db"] = out["loudness"] > 0
    out["is_short_snippet"] = out["duration_ms"] < 30_000

    q1_dur, q3_dur = out["duration_ms"].quantile([0.25, 0.75])
    iqr_dur = q3_dur - q1_dur
    out["is_duration_iqr_outlier"] = (
        (out["duration_ms"] < q1_dur - 1.5 * iqr_dur)
        | (out["duration_ms"] > q3_dur + 1.5 * iqr_dur)
    )

    if tempo_strategy == "nan":
        out.loc[out["is_invalid_tempo"], "tempo"] = np.nan
    elif tempo_strategy == "drop":
        out = out.loc[~out["is_invalid_tempo"]].reset_index(drop=True)
    elif tempo_strategy != "retain":
        raise ValueError(f"Unknown tempo_strategy: {tempo_strategy}")

    if loudness_strategy == "clip":
        out["loudness"] = out["loudness"].clip(upper=0.0)
    elif loudness_strategy == "drop":
        out = out.loc[~out["is_loudness_above_0db"]].reset_index(drop=True)
    elif loudness_strategy != "flag":
        raise ValueError(f"Unknown loudness_strategy: {loudness_strategy}")

    return out


def convert_categorical_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Convert semantic categorical columns to pandas category dtype."""
    out = df.copy()
    cat_cols = [
        "playlist_genre",
        "playlist_subgenre",
        "primary_genre",
        "release_date_precision",
        "release_decade",
        "key",
        "mode",
        "key_label",
        "mode_label",
        "duration_category",
        "speech_category",
        "mood_quadrant",
    ]
    for col in cat_cols:
        if col in out.columns:
            out[col] = out[col].astype("category")
    return out
