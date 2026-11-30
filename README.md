# Final Project — Data Wrangling (`Spotify Genre Dataset`)

**Course:** Teknik Sampling dan Data Wrangling (Bachelor of Data Science — Institut Teknologi Sepuluh Nopember)  
**Group Members:**
- **Evan Rakadani Tsaqif** (`5052251016`)
- **Zefanya Zachary Soelistiono** (`5052251032`)

---

## 1. Project Objectives
Proyek ini membangun pipeline *data wrangling* end-to-end yang terukur dan *reproducible* pada dataset **Spotify Songs** (`spotify_songs.csv`), mulai dari *profiling*, *data quality assessment*, *missing-data treatment*, *cleaning & standardization*, *feature transformation*, *data integration*, hingga *sensitivity analysis* untuk mendukung tiga pertanyaan analitis utama:
1. **AQ1 (Cross-Genre Exposure):** Apakah lagu yang muncul di lebih dari satu `playlist_genre` memiliki rata-rata/median `track_popularity` yang lebih tinggi dibanding lagu yang eksklusif di satu genre?
2. **AQ2 (Audio Features vs Popularity):** Apakah hubungan fitur audio (`danceability`, `energy`, `valence`, `acousticness`, `duration_ms`) dengan `track_popularity` seragam di semua musik atau berbeda tiap `playlist_genre`?
3. **AQ3 (Temporal Audio Trends):** Bagaimana pergeseran tren durasi lagu (`duration_ms`), tingkat kekerasan suara (`loudness`), dan karakter akustik (`acousticness`) berdasarkan tahun/dekade rilis (`track_album_release_date`)?

---

## 2. Dataset Overview & Source
- **Source:** [Final Project Dataset Repository (Spotify Genre Dataset)](https://github.com/neni1705/FinalProject_DataWrangling-DS-ITS/tree/488de37a5a559275194d62baa48812ce69d2307c/Dataset) (berasal dari TidyTuesday / `spotifyr`, dokumentasi asli di [`readmespotify_dataset.md`](readmespotify_dataset.md)).
- **Raw Dimensions:** `32.833` baris (*track-playlist entries*) × `23` kolom (`28.356` `track_id` unik, `471` `playlist_id`, `6` genre, `24` subgenre).
- **Data Dictionary:** Lihat [`reports/data_dictionary.csv`](reports/data_dictionary.csv).

---

## 3. Repository Structure
```text
.
├── notebooks/
│   ├── 01_data_understanding.ipynb        # Task A (Data Gathering, Profiling & Data Dictionary)
│   ├── 02_quality_assessment.ipynb        # Task B (Quality Audit, Outliers, Issue Log & DQ Indicators)
│   └── 03_cleaning_transformation.ipynb   # Task C (Cleaning, Transformation, Integration & Sensitivity)
├── spotify_songs.csv                  # Original raw dataset (immutable)
├── readmespotify_dataset.md           # Upstream dataset documentation & dictionary
├── Final_Project_Instructions.md      # Course project specification & rubric
├── requirements.txt                   # Python dependencies
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── profiling.py                   # Part A reusable profiling & data dictionary functions
│   ├── quality_assessment.py          # Part B reusable audit, validation & DQ indicator functions
│   ├── cleaning.py                    # Part C1-C2 reusable cleaning & standardization functions
│   └── transformation.py              # Part C3-C4 reusable feature engineering & integration functions
├── data/
│   ├── interim/
│   │   ├── track_exposure_summary.csv     # Derived Table 1 (per-track cross-genre exposure)
│   │   └── subgenre_audio_baseline.csv    # Derived Table 2 (per-subgenre audio & popularity baseline)
│   └── processed/
│       ├── spotify_songs_cleaned.csv      # Preliminary cleaned entries (32,246 rows x 64 cols)
│       └── spotify_tracks_cleaned.csv     # Preliminary cleaned unique tracks (28,352 rows x 55 cols)
├── reports/
│   ├── data_dictionary.csv
│   ├── quality_issue_log.csv
│   ├── c1_imputation_comparison.csv
│   ├── c3_before_after_scaling.csv
│   ├── c5_sensitivity_aq1_dedup.csv
│   ├── c5_sensitivity_aq2_outliers.csv
│   ├── c5_sensitivity_aq3_dates.csv
│   └── part_c_before_after_quality.csv
└── figures/
    ├── c1_imputation_comparison.png
    ├── c3_genre_zscore_heatmap.png
    └── c5_sensitivity_analysis.png
```

---

## 4. Methodology Summary (Weeks 13–14 Checkpoint)
- **Task A ([`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb)):** Identifikasi unit observasi (*track-playlist entry*), inspeksi struktur & tipe variabel, pembuatan kamus data, dan perumusan 3 pertanyaan analitis (AQ1–AQ3).
- **Task B ([`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb)):** Audit missingness (`5` baris metadata kosong), duplikat (`0` exact; `582` duplikat `(track_id, playlist_id)`), format tanggal campuran (`YYYY-MM-DD`, `YYYY-MM`, `YYYY`), pelanggaran aturan domain (`1` `tempo=0`, `6` `loudness > 0 dB`), deteksi outlier IQR + boxplot, penyusunan `quality_issue_log.csv`, dan 4 indikator kualitas data kuantitatif.
- **Task C ([`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb)):**
  - **C1 (Missing Data):** Evaluasi *drop vs placeholder* pada 5 baris metadata hilang + eksperimen missingness terkontrol (`10%` MCAR & MAR pada `loudness`) membandingkan *Global Median*, *Subgenre Median*, dan *IterativeImputer (MICE)*.
  - **C2 (Cleaning & Standardization):** Normalisasi `1.257` entri teks `playlist_name` (spasi ganda & karakter tersembunyi Unicode), penghapusan `5` baris metadata hilang, deduplikasi `582` pasangan `(track_id, playlist_id)`, ekstraksi tanggal multi-granularitas, penanganan `tempo=0` menjadi `NaN` + flagging outlier, serta konversi tipe kategorikal.
  - **C3 (Transformation):** 6 operasi transformasi (normalisasi string, fitur temporal, konstruksi fitur domain & kuadran mood, z-score scaling + tabel *Before vs After*, agregasi genre/dekade, serta filtering & ranking).
  - **C4 (Integration):** Konstruksi dan penggabungan tervalidasi (`m:1`) dari `track_exposure_summary` dan `subgenre_audio_baseline`.
  - **C5 (Sensitivity Analysis):** Evaluasi dampak strategi deduplikasi (AQ1), perlakuan outlier/boundary (AQ2), dan pembuangan tanggal parsial terhadap bias historis dekade 1950s–1980s (AQ3).

---

## 5. Reproducibility Instructions
1. Clone repository dan masuk ke direktori proyek:
   ```bash
   git clone https://github.com/efanmenuliskode/final-project-data-wrangling-016-032.git
   cd final-project-data-wrangling-016-032
   ```
2. Instal seluruh dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan notebook secara berurutan (atau eksekusi langsung Part C dari raw data):
   - [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) — Task A
   - [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb) — Task B
   - [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb) — Task C (otomatis membaca `spotify_songs.csv` lokal dan mengekspor seluruh artefak ke `data/`, `reports/`, dan `figures/`).

---

## 6. Member Contributions (Week 14 Checkpoint)
- **Evan Rakadani Tsaqif (`5052251016`):** Task A (Data Gathering, Profiling, Data Dictionary, Analytical Questions) & Task B (Data Quality Assessment, Audit Rules, Outlier Detection, Initial `quality_issue_log.csv`, Quantitative DQ Indicators) pada [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) dan [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb).
- **Zefanya Zachary Soelistiono (`5052251032`):** Task C (Missing-Data Comparison & Controlled Experiment, Cleaning & Standardization, Feature Transformation, Derived-Table Integration, Sensitivity Analysis) pada [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb) serta modularisasi kode di [`src/`](src/) dan penataan dokumentasi repositori.

---

## 7. Next Steps (Weeks 15–16)
- **Task D:** Implementasi ≥5 automated validation checks (`PASS/FAIL`) dan perbandingan formal skor kualitas data *before-vs-after*.
- **Task E:** Exploratory Data Analysis (EDA) mendalam untuk menjawab AQ1–AQ3 beserta interpretasi dan batasan preprocessing.
- **Task F:** Finalisasi laporan proyek dan publikasi Kaggle Notebook.
