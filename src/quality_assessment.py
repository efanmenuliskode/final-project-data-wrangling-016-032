"""Reusable data quality assessment utilities for Part B."""

from __future__ import annotations

import pandas as pd


NUMERIC_AUDIO_COLS = [
    "track_popularity",
    "danceability",
    "energy",
    "loudness",
    "speechiness",
    "acousticness",
    "instrumentalness",
    "liveness",
    "valence",
    "tempo",
    "duration_ms",
]


def summarize_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Quantify missing values and missingness percentages per column (Task B1)."""
    return pd.DataFrame(
        {
            "missing_count": df.isna().sum(),
            "missing_percent": (df.isna().mean() * 100).round(2),
        }
    )


def summarize_duplicates(df: pd.DataFrame) -> dict[str, int]:
    """Audit exact, composite-key, track-level, and name+artist duplicates (Task B2)."""
    return {
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "duplicate_track_playlist": int(
            df.duplicated(subset=["track_id", "playlist_id"]).sum()
        ),
        "duplicate_track_id": int(df.duplicated(subset=["track_id"]).sum()),
        "duplicate_name_artist": int(
            df.duplicated(subset=["track_name", "track_artist"]).sum()
        ),
    }


def get_validation_rules(df: pd.DataFrame) -> dict[str, pd.Series]:
    """Evaluate domain and range validation rules per the Data Dictionary (Task B3)."""
    return {
        "track_popularity (0-100)": ~df["track_popularity"].between(0, 100),
        "danceability (0-1)": ~df["danceability"].between(0, 1),
        "energy (0-1)": ~df["energy"].between(0, 1),
        "key (-1 to 11)": ~df["key"].between(-1, 11),
        "mode (0 or 1)": ~df["mode"].isin([0, 1]),
        "loudness (-60 to 0 dB)": ~df["loudness"].between(-60, 0),
        "speechiness (0-1)": ~df["speechiness"].between(0, 1),
        "acousticness (0-1)": ~df["acousticness"].between(0, 1),
        "instrumentalness (0-1)": ~df["instrumentalness"].between(0, 1),
        "liveness (0-1)": ~df["liveness"].between(0, 1),
        "valence (0-1)": ~df["valence"].between(0, 1),
        "tempo (> 0 BPM)": df["tempo"] <= 0,
        "duration_ms (> 0 ms)": df["duration_ms"] <= 0,
    }


def summarize_domain_violations(df: pd.DataFrame) -> pd.DataFrame:
    """Return a summary table of domain/range rule violations (Task B3)."""
    rules = get_validation_rules(df)
    return pd.DataFrame(
        {
            "rule": list(rules.keys()),
            "violations": [int(cond.sum()) for cond in rules.values()],
        }
    )


def compute_iqr_outliers(
    df: pd.DataFrame, cols: list[str] | None = None
) -> pd.DataFrame:
    """Detect potential outliers using the 1.5 * IQR rule across numerical features (Task B4)."""
    target_cols = cols or [c for c in NUMERIC_AUDIO_COLS if c in df.columns]
    records = []
    for col in target_cols:
        s = df[col].dropna()
        q1 = s.quantile(0.25)
        q3 = s.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        flag = (s < lower) | (s > upper)
        records.append(
            {
                "variable": col,
                "skewness": round(float(s.skew()), 2),
                "lower_bound": round(float(lower), 3),
                "upper_bound": round(float(upper), 3),
                "outlier_count": int(flag.sum()),
                "outlier_pct (%)": round(float(flag.mean() * 100), 2),
            }
        )
    return pd.DataFrame(records)


def compute_dq_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate the four quantitative data quality indicators from Task B6."""
    total_rows = len(df)
    total_cells = df.size

    completeness_rate = (1 - df.isna().sum().sum() / total_cells) * 100
    row_uniqueness_rate = (1 - df.duplicated().sum() / total_rows) * 100
    date_consistency_rate = (
        df["track_album_release_date"].astype(str).str.len().eq(10).sum() / total_rows
    ) * 100

    rules = get_validation_rules(df)
    any_invalid = pd.concat(rules.values(), axis=1).any(axis=1)
    validity_rate = (1 - any_invalid.sum() / total_rows) * 100

    return pd.DataFrame(
        {
            "Data Quality Dimension": [
                "Completeness (Cell-level)",
                "Uniqueness (Exact Row-level)",
                "Format Consistency (Release Date YYYY-MM-DD)",
                "Validity (Range & Domain Rules)",
            ],
            "Indicator Definition": [
                "Proporsi sel non-missing terhadap total sel",
                "Proporsi baris unik terhadap total baris",
                "Proporsi tanggal rilis berformat standar 10 karakter",
                "Proporsi baris tanpa pelanggaran batas nilai audio",
            ],
            "Score (%)": [
                round(float(completeness_rate), 2),
                round(float(row_uniqueness_rate), 2),
                round(float(date_consistency_rate), 2),
                round(float(validity_rate), 2),
            ],
        }
    )
