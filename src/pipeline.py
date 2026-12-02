"""End-to-end reproducible data wrangling and validation pipeline (Task D)."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.cleaning import (
    clean_text_metadata,
    convert_categorical_dtypes,
    handle_missing_metadata,
    load_raw_spotify,
    parse_release_dates,
    resolve_within_playlist_duplicates,
    treat_invalid_and_outlier_flags,
)
from src.transformation import (
    add_zscore_features,
    build_deduplicated_track_table,
    build_subgenre_baseline_table,
    build_track_exposure_table,
    construct_domain_features,
    integrate_derived_tables,
)
from src.validation import (
    compare_quality_before_after,
    plot_quality_before_after,
    run_validation_suite,
)


def run_pipeline(project_root: Path | None = None) -> int:
    """Execute the full wrangling, integration, validation, and quality comparison pipeline."""
    root = project_root or PROJECT_ROOT

    for rel_dir in ("data/interim", "data/processed", "reports", "figures"):
        (root / rel_dir).mkdir(parents=True, exist_ok=True)

    raw_path = root / "spotify_songs.csv"
    df_raw = load_raw_spotify(raw_path)
    print(f"[1/5] Loaded raw dataset: {df_raw.shape[0]:,} rows x {df_raw.shape[1]} cols")

    # Task C2: Cleaning & standardization
    df = clean_text_metadata(df_raw)
    df = handle_missing_metadata(df, strategy="drop")
    df = resolve_within_playlist_duplicates(df, strategy="keep_first")
    df = parse_release_dates(df)
    df = treat_invalid_and_outlier_flags(df, tempo_strategy="nan", loudness_strategy="flag")

    # Task C3: Feature construction, scaling & categorical typing
    df = construct_domain_features(df, reference_year=2020)
    df = add_zscore_features(df)
    df = convert_categorical_dtypes(df)

    # Task C4: Derived tables & validated integration
    df_exposure = build_track_exposure_table(df)
    df_baseline = build_subgenre_baseline_table(df)
    df_clean = integrate_derived_tables(df, df_exposure, df_baseline)
    df_tracks = build_deduplicated_track_table(df_clean)
    print(
        f"[2/5] Produced df_clean={df_clean.shape}, df_tracks={df_tracks.shape}, "
        f"df_exposure={df_exposure.shape}, df_baseline={df_baseline.shape}"
    )

    # Persist interim & processed CSV outputs
    df_exposure.to_csv(root / "data/interim/track_exposure_summary.csv", index=False)
    df_baseline.to_csv(root / "data/interim/subgenre_audio_baseline.csv", index=False)
    df_clean.to_csv(root / "data/processed/spotify_songs_cleaned.csv", index=False)
    df_tracks.to_csv(root / "data/processed/spotify_tracks_cleaned.csv", index=False)
    print("[3/5] Saved interim and processed CSV datasets")

    # Task D1: Automated validation suite (VAL-01..VAL-10)
    val_df = run_validation_suite(
        df_raw=df_raw,
        df_clean=df_clean,
        df_tracks=df_tracks,
        df_exposure=df_exposure,
        df_baseline=df_baseline,
    )
    val_report_path = root / "reports/validation_results.csv"
    val_df.to_csv(val_report_path, index=False)

    n_pass = int((val_df["status"] == "PASS").sum())
    n_fail = int((val_df["status"] == "FAIL").sum())
    print(f"[4/5] Validation Suite: {n_pass}/{len(val_df)} PASS, {n_fail} FAIL")
    for _, row in val_df.iterrows():
        print(f"  - {row['check_id']} [{row['status']}] {row['check_name']}: {row['actual']}")

    # Task D2: Before-vs-after data quality comparison & visualization
    comp_df = compare_quality_before_after(df_raw, df_clean)
    comp_report_path = root / "reports/quality_comparison.csv"
    comp_df.to_csv(comp_report_path, index=False)

    fig_path = plot_quality_before_after(
        comp_df, root / "figures/d_quality_before_after.png"
    )
    print(f"[5/5] Saved {comp_report_path.relative_to(root)} and {fig_path.relative_to(root)}")

    if n_fail > 0:
        print("ERROR: One or more validation checks FAILED.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run_pipeline())
