"""Reusable feature construction, scaling, aggregation, and integration utilities (Task C)."""

from __future__ import annotations

import numpy as np
import pandas as pd

PITCH_CLASS_MAP = {
    -1: "Unknown",
    0: "C",
    1: "C#/Db",
    2: "D",
    3: "D#/Eb",
    4: "E",
    5: "F",
    6: "F#/Gb",
    7: "G",
    8: "G#/Ab",
    9: "A",
    10: "A#/Bb",
    11: "B",
}

MODE_MAP = {0: "Minor", 1: "Major"}

AUDIO_SCALE_COLS = [
    "danceability",
    "energy",
    "loudness",
    "speechiness",
    "acousticness",
    "instrumentalness",
    "liveness",
    "valence",
    "tempo",
    "duration_min",
]


def construct_domain_features(
    df: pd.DataFrame, reference_year: int = 2020
) -> pd.DataFrame:
    """Construct domain-meaningful musical, temporal, and categorical features."""
    out = df.copy()

    out["duration_min"] = (out["duration_ms"] / 60_000.0).round(4)
    out["duration_category"] = pd.cut(
        out["duration_min"],
        bins=[-np.inf, 2.5, 4.5, np.inf],
        labels=["Short (<2.5 min)", "Standard (2.5-4.5 min)", "Long (>4.5 min)"],
    )

    if "release_year" in out.columns:
        out["album_age_years"] = (reference_year - out["release_year"]).astype("Int64")

    out["key_label"] = out["key"].map(PITCH_CLASS_MAP).fillna("Unknown")
    out["mode_label"] = out["mode"].map(MODE_MAP).fillna("Unknown")

    out["speech_category"] = pd.cut(
        out["speechiness"],
        bins=[-np.inf, 0.33, 0.66, np.inf],
        labels=["Music (<0.33)", "Mixed Music & Speech (0.33-0.66)", "Spoken Word (>0.66)"],
    )

    out["is_instrumental"] = out["instrumentalness"] > 0.5
    out["is_live_recording"] = out["liveness"] > 0.8

    out["mood_quadrant"] = np.select(
        [
            (out["valence"] >= 0.5) & (out["energy"] >= 0.5),
            (out["valence"] >= 0.5) & (out["energy"] < 0.5),
            (out["valence"] < 0.5) & (out["energy"] >= 0.5),
        ],
        [
            "Happy / Energetic",
            "Calm / Positive",
            "Intense / Angry",
        ],
        default="Sad / Melancholic",
    )

    return out


def add_zscore_features(
    df: pd.DataFrame, cols: list[str] | None = None
) -> pd.DataFrame:
    """Add z-score standardized versions of continuous audio features (handling NaN safely)."""
    out = df.copy()
    target_cols = cols or [c for c in AUDIO_SCALE_COLS if c in out.columns]
    for col in target_cols:
        mean = out[col].mean(skipna=True)
        std = out[col].std(skipna=True, ddof=0)
        if std and not np.isnan(std):
            out[f"{col}_z"] = ((out[col] - mean) / std).round(4)
        else:
            out[f"{col}_z"] = np.nan
    return out


def build_track_exposure_table(df: pd.DataFrame) -> pd.DataFrame:
    """Construct Derived Table 1: per-track playlist and cross-genre exposure summary."""
    exposure = (
        df.groupby("track_id", as_index=False)
        .agg(
            track_playlist_count=("playlist_id", "nunique"),
            track_entry_count=("playlist_id", "size"),
            track_genre_count=("playlist_genre", "nunique"),
            track_subgenre_count=("playlist_subgenre", "nunique"),
            genres_appeared=(
                "playlist_genre",
                lambda s: ", ".join(sorted(s.dropna().astype(str).unique())),
            ),
        )
    )
    exposure["is_cross_genre"] = exposure["track_genre_count"] > 1
    return exposure


def build_subgenre_baseline_table(df: pd.DataFrame) -> pd.DataFrame:
    """Construct Derived Table 2: subgenre-level audio and popularity baselines."""
    baseline = (
        df.groupby(["playlist_genre", "playlist_subgenre"], as_index=False, observed=True)
        .agg(
            subgenre_entry_count=("track_id", "size"),
            subgenre_unique_tracks=("track_id", "nunique"),
            subgenre_median_popularity=("track_popularity", "median"),
            subgenre_mean_popularity=("track_popularity", "mean"),
            subgenre_mean_danceability=("danceability", "mean"),
            subgenre_mean_energy=("energy", "mean"),
            subgenre_mean_loudness=("loudness", "mean"),
            subgenre_mean_acousticness=("acousticness", "mean"),
            subgenre_median_duration_min=("duration_min", "median"),
        )
    )
    num_cols = baseline.select_dtypes(include="number").columns
    for col in num_cols:
        if col not in ("subgenre_entry_count", "subgenre_unique_tracks"):
            baseline[col] = baseline[col].round(4)
    return baseline


def integrate_derived_tables(
    df: pd.DataFrame,
    track_exposure_df: pd.DataFrame,
    subgenre_baseline_df: pd.DataFrame,
) -> pd.DataFrame:
    """Integrate track exposure and subgenre baseline tables with strict structural validation."""
    n_before = len(df)
    merged = df.merge(
        track_exposure_df,
        on="track_id",
        how="left",
        validate="m:1",
    )
    merged = merged.merge(
        subgenre_baseline_df[
            [
                "playlist_genre",
                "playlist_subgenre",
                "subgenre_median_popularity",
                "subgenre_mean_popularity",
                "subgenre_mean_energy",
                "subgenre_mean_danceability",
            ]
        ],
        on=["playlist_genre", "playlist_subgenre"],
        how="left",
        validate="m:1",
    )
    if len(merged) != n_before:
        raise AssertionError(
            f"Row count changed after integration: {n_before} -> {len(merged)}"
        )
    merged["popularity_vs_subgenre_median"] = (
        merged["track_popularity"] - merged["subgenre_median_popularity"]
    ).round(2)
    return merged


def build_deduplicated_track_table(df_integrated: pd.DataFrame) -> pd.DataFrame:
    """Create a track-level deduplicated dataset (one row per unique track_id)."""
    drop_entry_cols = [
        "playlist_name",
        "playlist_id",
        "playlist_genre",
        "playlist_subgenre",
        "playlist_subgenres_in_entry",
        "subgenre_median_popularity",
        "subgenre_mean_popularity",
        "subgenre_mean_energy",
        "subgenre_mean_danceability",
        "popularity_vs_subgenre_median",
    ]
    # Preserve primary_genre as first-seen genre for optional single-label grouping
    primary_genre = (
        df_integrated.groupby("track_id", sort=False)["playlist_genre"]
        .first()
        .rename("primary_genre")
    )
    tracks = (
        df_integrated.drop_duplicates(subset=["track_id"], keep="first")
        .drop(columns=[c for c in drop_entry_cols if c in df_integrated.columns])
        .merge(primary_genre, on="track_id", how="left")
        .reset_index(drop=True)
    )
    return tracks
