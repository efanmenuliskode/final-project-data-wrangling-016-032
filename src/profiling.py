"""Reusable data gathering, profiling, and dictionary utilities for Part A."""

from __future__ import annotations

import pandas as pd


DATA_DICTIONARY_ROWS = [
    ("track_id", "character", "22-character alphanumeric string (non-null)", "Song unique ID"),
    ("track_name", "character", "Non-empty text string", "Song Name"),
    ("track_artist", "character", "Non-empty text string", "Song Artist"),
    ("track_popularity", "double", "Integer/numeric in [0, 100]", "Song Popularity (0-100) where higher is better"),
    ("track_album_id", "character", "22-character alphanumeric string (non-null)", "Album unique ID"),
    ("track_album_name", "character", "Non-empty text string", "Song album name"),
    ("track_album_release_date", "character", "Date string YYYY-MM-DD (or partial YYYY-MM / YYYY)", "Date when album released"),
    ("playlist_name", "character", "Non-empty text string", "Name of playlist"),
    ("playlist_id", "character", "22-character alphanumeric string (non-null)", "Playlist ID"),
    ("playlist_genre", "character", "6 distinct lowercase categories (edm, latin, pop, r&b, rap, rock)", "Playlist genre"),
    ("playlist_subgenre", "character", "24 distinct lowercase categories", "Playlist subgenre"),
    ("danceability", "double", "Continuous float in [0.0, 1.0]", "Suitability of a track for dancing"),
    ("energy", "double", "Continuous float in [0.0, 1.0]", "Perceptual measure of intensity and activity"),
    ("key", "double", "Integer in [-1, 11] (-1 = no key detected, 0 = C, ..., 11 = B)", "Estimated overall pitch class of the track"),
    ("loudness", "double", "Continuous float typically in [-60.0, 0.0] dB", "Overall average loudness in decibels (dB)"),
    ("mode", "double", "Binary integer {0, 1} (1 = Major, 0 = Minor)", "Modality (major or minor) of a track"),
    ("speechiness", "double", "Continuous float in [0.0, 1.0]", "Presence of spoken words in a track"),
    ("acousticness", "double", "Continuous float in [0.0, 1.0]", "Confidence measure of whether the track is acoustic"),
    ("instrumentalness", "double", "Continuous float in [0.0, 1.0]", "Predicts whether a track contains no vocals"),
    ("liveness", "double", "Continuous float in [0.0, 1.0]", "Detects presence of an audience in the recording"),
    ("valence", "double", "Continuous float in [0.0, 1.0]", "Musical positiveness conveyed by a track"),
    ("tempo", "double", "Positive float > 0 BPM", "Estimated tempo in beats per minute (BPM)"),
    ("duration_ms", "double", "Positive integer > 0 ms", "Duration of song in milliseconds"),
]


def get_data_dictionary() -> pd.DataFrame:
    """Return the Spotify dataset data dictionary as a DataFrame."""
    return pd.DataFrame(
        DATA_DICTIONARY_ROWS,
        columns=["variable", "raw_class", "expected_values", "description"],
    )


def profile_dataset_structure(df: pd.DataFrame) -> dict[str, int]:
    """Summarize observation counts, key cardinalities, and composite key duplicates (Task A2/A3)."""
    return {
        "total_rows": int(len(df)),
        "total_columns": int(df.shape[1]),
        "unique_track_id": int(df["track_id"].nunique()),
        "unique_playlist_id": int(df["playlist_id"].nunique()),
        "unique_track_album_id": int(df["track_album_id"].nunique()),
        "unique_playlist_genre": int(df["playlist_genre"].nunique()),
        "unique_playlist_subgenre": int(df["playlist_subgenre"].nunique()),
        "duplicate_track_playlist_pairs": int(
            df.duplicated(subset=["track_id", "playlist_id"]).sum()
        ),
    }


def summarize_variable_types(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-column dtype, non-null count, missing count, and cardinality."""
    return pd.DataFrame(
        {
            "column": df.columns,
            "dtype": df.dtypes.astype(str).values,
            "non_null_count": df.notna().sum().values,
            "missing_count": df.isna().sum().values,
            "nunique": df.nunique(dropna=True).values,
        }
    )
