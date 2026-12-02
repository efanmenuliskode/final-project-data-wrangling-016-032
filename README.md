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
- **Storage Note:** File sumber asli `spotify_songs.csv` dipertahankan di *root* repositori (berbeda dari tata letak ilustrasi `data/raw/` di Seksi 8 `Final_Project_Instructions.md`) agar kompatibel dengan notebook Parts A–C, sementara fungsi `load_raw_spotify()` di [`src/cleaning.py`](src/cleaning.py) mendukung *fallback* otomatis ke `data/raw/spotify_songs.csv`.

---

## 3. Repository Structure
```text
.
├── notebooks/
│   ├── 01_data_understanding.ipynb        # Task A (Data Gathering, Profiling & Data Dictionary)
│   ├── 02_quality_assessment.ipynb        # Task B (Quality Audit, Outliers, Issue Log & DQ Indicators)
│   ├── 03_cleaning_transformation.ipynb   # Task C (Cleaning, Transformation, Integration & Sensitivity)
│   └── 04_validation_eda.ipynb            # Task D & E (Automated Validation, Quality Comparison & EDA)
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
│   ├── transformation.py              # Part C3-C4 reusable feature engineering & integration functions
│   ├── validation.py                  # Part D reusable validation suite (VAL-01..10) & quality comparison
│   └── pipeline.py                    # End-to-end reproducible Task C -> Task D CLI pipeline
├── data/
│   ├── interim/
│   │   ├── track_exposure_summary.csv     # Derived Table 1 (per-track cross-genre exposure, 28,352 x 7)
│   │   └── subgenre_audio_baseline.csv    # Derived Table 2 (per-subgenre audio & popularity baseline, 24 x 11)
│   └── processed/
│       ├── spotify_songs_cleaned.csv      # Validated cleaned entries (32,246 rows x 64 cols)
│       └── spotify_tracks_cleaned.csv     # Validated cleaned unique tracks (28,352 rows x 55 cols)
├── reports/
│   ├── data_dictionary.csv
│   ├── quality_issue_log.csv
│   ├── c1_imputation_comparison.csv
│   ├── c3_before_after_scaling.csv
│   ├── c5_sensitivity_aq1_dedup.csv
│   ├── c5_sensitivity_aq2_outliers.csv
│   ├── c5_sensitivity_aq3_dates.csv
│   ├── part_c_before_after_quality.csv
│   ├── validation_results.csv             # Task D 10-check automated validation report (10/10 PASS)
│   ├── quality_comparison.csv             # Task D 8-indicator before-vs-after quality comparison
│   ├── eda_summary_aq1_cross_genre.csv    # Task E AQ1 summary & non-parametric test results
│   ├── eda_summary_aq2_correlations.csv   # Task E AQ2 Spearman & Pearson correlations by genre
│   └── eda_summary_aq3_decades.csv        # Task E AQ3 temporal audio trends by release_decade
└── figures/
    ├── c1_imputation_comparison.png
    ├── c3_genre_zscore_heatmap.png
    ├── c5_sensitivity_analysis.png
    ├── d_quality_before_after.png         # Task D before-vs-after data quality dumbbell chart
    ├── e1_aq1_cross_genre_popularity.png  # Task E AQ1 cross-genre vs single-genre popularity
    ├── e2_aq2_audio_popularity_by_genre.png # Task E AQ2 correlation heatmap across 6 genres + Global
    ├── e3_aq3_temporal_audio_trends.png   # Task E AQ3 duration, loudness & acousticness across decades
    └── e4_preprocessing_impact_eda.png    # Task E impact of C5 deduplication & partial-date decisions
```

---

## 4. Methodology Summary (Tasks A–E)
- **Task A ([`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb)):** Identifikasi unit observasi (*track-playlist entry*), inspeksi struktur & tipe variabel, pembuatan kamus data, dan perumusan 3 pertanyaan analitis (AQ1–AQ3).
- **Task B ([`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb)):** Audit missingness (`5` baris metadata kosong), duplikat (`0` exact; `582` duplikat `(track_id, playlist_id)`), format tanggal campuran (`YYYY-MM-DD`, `YYYY-MM`, `YYYY`), pelanggaran aturan domain (`1` `tempo=0`, `6` `loudness > 0 dB`), deteksi outlier IQR + boxplot, penyusunan `quality_issue_log.csv`, dan 4 indikator kualitas data kuantitatif.
- **Task C ([`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb)):**
  - **C1 (Missing Data):** Evaluasi *drop vs placeholder* pada 5 baris metadata hilang + eksperimen missingness terkontrol (`10%` MCAR & MAR pada `loudness`) membandingkan *Global Median*, *Subgenre Median*, dan *IterativeImputer (MICE)*.
  - **C2 (Cleaning & Standardization):** Normalisasi `1.257` entri teks `playlist_name` (spasi ganda & karakter tersembunyi Unicode), penghapusan `5` baris metadata hilang, deduplikasi `582` pasangan `(track_id, playlist_id)`, ekstraksi tanggal multi-granularitas, penanganan `tempo=0` menjadi `NaN` + flagging outlier, serta konversi tipe kategorikal.
  - **C3 (Transformation):** 6 operasi transformasi (normalisasi string, fitur temporal, konstruksi fitur domain & kuadran mood, z-score scaling + tabel *Before vs After*, agregasi genre/dekade, serta filtering & ranking).
  - **C4 (Integration):** Konstruksi dan penggabungan tervalidasi (`m:1`) dari `track_exposure_summary` dan `subgenre_audio_baseline`.
  - **C5 (Sensitivity Analysis):** Evaluasi dampak strategi deduplikasi (AQ1), perlakuan outlier/boundary (AQ2), dan pembuangan tanggal parsial terhadap bias historis dekade 1950s–1980s (AQ3).
- **Task D ([`src/validation.py`](src/validation.py), [`src/pipeline.py`](src/pipeline.py), Bagian 1 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb)):**
  - **Automated Validation (`VAL-01`–`VAL-10`):** Memverifikasi skema kolom (`64` & `55`), kecocokan tipe numerik/boolean/integer/kategorikal, nol missing pada metadata/identifier inti, batas domain audio & tahun rilis (`[1950, 2020]`), keunikan kunci `(track_id, playlist_id)` dan `track_id` (`28.352`), konsistensi formula fitur turunan, integritas penggabungan (`32.246` & `28.352`), kebersihan teks/Unicode, dan imutabilitas data mentah (`32.833 × 23`) — seluruh `10/10` cek berstatus `PASS` di [`reports/validation_results.csv`](reports/validation_results.csv).
  - **Before-vs-After Quality Comparison:** Membandingkan 8 indikator kualitas kuantitatif pada [`reports/quality_comparison.csv`](reports/quality_comparison.csv) dan [`figures/d_quality_before_after.png`](figures/d_quality_before_after.png) (termasuk peningkatan *composite-key uniqueness* `98.23% -> 100.00%`, *temporal parseability* `94.26% -> 100.00%`, *text cleanliness* `96.17% -> 100.00%`, *categorical typing* `0.00% -> 100.00%`, serta dokumentasi `6` baris `loudness > 0 dB` ber-flag).
- **Task E (Bagian 2 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb)):**
  - **AQ1 (Cross-Genre Exposure):** Pada `28.352` track unik, lagu *cross-genre* (`5.4%`, `n=1.532`) memiliki popularitas jauh lebih tinggi (median `69.0`, mean `62.36`) dibanding *single-genre* (median `41.0`, mean `38.02`; Mann-Whitney $p < 10^{-300}$, Kruskal-Wallis $H = 1567.29$ naik hingga median `87.0` pada `4+` genre).
  - **AQ2 (Audio Features vs Popularity across Genres):** Analisis diperluas dari 5 fitur inti pada Task A5 menjadi **9 fitur audio** (`danceability`, `energy`, `valence`, `acousticness`, `duration_min`, `loudness`, `instrumentalness`, `speechiness`, `tempo`). Hubungan fitur audio dengan popularitas bersifat heterogen antar-genre (mis. `danceability` positif signifikan pada `rap` $\rho = 0.1686$ dan `pop` $\rho = 0.1024$ tetapi mendekati nol pada `edm`; `valence` positif pada `edm` $\rho = 0.1146$ namun negatif pada `r&b` $\rho = -0.1360$; `loudness` terkuat pada `latin` $\rho = 0.2286$).
  - **AQ3 (Temporal Audio Trends):** Analisis lintas dekade (`1960s`–`2020s`, dengan catatan `1950s` hanya `n=3`) menunjukkan pola "loudness war" (median `loudness` naik dari `-9.45 dB` di `1960s` ke `-5.88 dB` di `2010s`), pemendekan durasi era streaming (median `4.36` menit di `1990s` turun menjadi `3.15` menit di `2020s`), serta penurunan `acousticness` dari era `1960s` menuju `1990s` lalu sedikit meningkat kembali pada `2010s`–`2020s`.
  - **Dampak Preprocessing & Batasan:** Demonstrasi sensitivitas deduplikasi (`AQ1`) dan pembuangan tanggal parsial (`23.8%–33.3%` kehilangan sampel pada `1950s`–`1980s` jika memakai `YYYY-MM-DD` ketat), serta pembahasan bias *playlist scraping*, artefak `track_popularity == 0`, bias `keep_first` pada `primary_genre`, dan batas snapshot dataset tahun `2020`.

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
3. Jalankan pipeline end-to-end berbasis *relative path* dari `spotify_songs.csv` (menghasilkan seluruh dataset terproses, laporan validasi `10/10 PASS`, tabel perbandingan kualitas, dan grafik `d_quality_before_after.png`):
   ```bash
   python src/pipeline.py
   ```
4. Untuk menelusuri analisis lengkap di Jupyter Notebook, jalankan secara berurutan:
   - [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) — Task A
   - [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb) — Task B
   - [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb) — Task C
   - [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb) — Task D & E (atau eksekusi ulang dengan `python -m nbconvert --to notebook --execute --inplace notebooks/04_validation_eda.ipynb`)

---

## 6. Member Contributions (Week 15 Progress)
- **Evan Rakadani Tsaqif (`5052251016`):** Task A (Data Gathering, Profiling, Data Dictionary, Analytical Questions) & Task B (Data Quality Assessment, Audit Rules, Outlier Detection, Initial `quality_issue_log.csv`, Quantitative DQ Indicators) pada [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) dan [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb); serta Task E (Exploratory Data Analysis AQ1–AQ3, uji non-parametrik & korelasi lintas genre, analisis tren dekade, dampak sensitivitas C5, dan interpretasi/batasan) pada Bagian 2 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb).
- **Zefanya Zachary Soelistiono (`5052251032`):** Task C (Missing-Data Comparison & Controlled Experiment, Cleaning & Standardization, Feature Transformation, Derived-Table Integration, Sensitivity Analysis) pada [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb); Task D (Automated Validation Suite `VAL-01`–`VAL-10`, Before-vs-After Quality Comparison, dan Reproducible Pipeline CLI) pada [`src/validation.py`](src/validation.py), [`src/pipeline.py`](src/pipeline.py), dan Bagian 1 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb); serta modularisasi kode di [`src/`](src/) dan pemeliharaan dokumentasi repositori.

---

## 7. Next Steps (Week 16 — Task F)
- **Task F:** Penyusunan laporan akhir proyek (`reports/final_report.md`), publikasi Kaggle Notebook (`notebooks/05_kaggle_publication.ipynb`), finalisasi slide presentasi PDF, dan pembaruan daftar kontribusi anggota akhir beserta tautan publikasi Kaggle.
