# Final Project — Data Wrangling (`Spotify Genre Dataset`)

**Course:** Teknik Sampling dan Data Wrangling (Bachelor of Data Science — Institut Teknologi Sepuluh Nopember)  
**Group Members:**

- **Evan Rakadani Tsaqif** (`5052251016`)
- **Zefanya Zachary Soelistiono** (`5052251032`)

---

## 1. Project Objectives

Proyek ini membangun pipeline _data wrangling_ end-to-end yang terukur dan _reproducible_ pada dataset **Spotify Songs** (`spotify_songs.csv`), mulai dari _profiling_, _data quality assessment_, _missing-data treatment_, _cleaning & standardization_, _feature transformation_, _data integration_, hingga _sensitivity analysis_ untuk mendukung tiga pertanyaan analitis utama:

1. **AQ1 (Cross-Genre Exposure):** Apakah lagu yang muncul di lebih dari satu `playlist_genre` memiliki rata-rata/median `track_popularity` yang lebih tinggi dibanding lagu yang eksklusif di satu genre?
2. **AQ2 (Audio Features vs Popularity):** Apakah hubungan fitur audio (`danceability`, `energy`, `valence`, `acousticness`, `duration_ms`) dengan `track_popularity` seragam di semua musik atau berbeda tiap `playlist_genre`?
3. **AQ3 (Temporal Audio Trends):** Bagaimana pergeseran tren durasi lagu (`duration_ms`), tingkat kekerasan suara (`loudness`), dan karakter akustik (`acousticness`) berdasarkan tahun/dekade rilis (`track_album_release_date`)?

---

## 2. Dataset Overview & Source

- **Source:** [Final Project Dataset Repository (Spotify Genre Dataset)](https://github.com/neni1705/FinalProject_DataWrangling-DS-ITS/tree/488de37a5a559275194d62baa48812ce69d2307c/Dataset) (berasal dari TidyTuesday / `spotifyr`, dokumentasi asli di [`readmespotify_dataset.md`](readmespotify_dataset.md)).
- **Raw Dimensions:** `32.833` baris (_track-playlist entries_) × `23` kolom (`28.356` `track_id` unik, `471` `playlist_id`, `6` genre, `24` subgenre).
- **Data Dictionary:** Lihat [`reports/data_dictionary.csv`](reports/data_dictionary.csv).
- **Storage Note:** File sumber asli `spotify_songs.csv` dipertahankan di _root_ repositori (berbeda dari tata letak ilustrasi `data/raw/` di Seksi 8 `Final_Project_Instructions.md`) agar kompatibel dengan notebook Parts A–C, sementara fungsi `load_raw_spotify()` di [`src/cleaning.py`](src/cleaning.py) mendukung _fallback_ otomatis ke `data/raw/spotify_songs.csv`.

---

## 3. Repository Structure

```text
.
├── notebooks/
│   ├── 01_data_understanding.ipynb        # Task A (Data Gathering, Profiling, Data Dictionary & Workflow)
│   ├── 02_quality_assessment.ipynb        # Task B (Quality Audit, Outliers, Issue Log & DQ Indicators)
│   ├── 03_cleaning_transformation.ipynb   # Task C (Cleaning, Transformation, Integration & Sensitivity)
│   ├── 04_validation_eda.ipynb            # Task D & E (Automated Validation, Quality Comparison & EDA)
│   └── 05_kaggle_publication.ipynb        # Task F (End-to-End Public Kaggle Publication Notebook)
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
│   ├── final_report.md                    # Task F comprehensive end-to-end final project report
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
├── figures/
│   ├── a6_workflow_diagram.png            # Task A6 end-to-end data wrangling workflow diagram
│   ├── b6_quality_assessment_summary.png  # Task B6 date formats & baseline 4 DQ indicators
│   ├── c1_imputation_comparison.png       # Task C1 controlled missingness (MCAR/MAR) comparison
│   ├── c3_genre_zscore_heatmap.png        # Task C3 standardized audio fingerprints across 6 genres
│   ├── c5_sensitivity_analysis.png        # Task C5 deduplication & partial-date sensitivity analysis
│   ├── d_quality_before_after.png         # Task D before-vs-after data quality dumbbell chart
│   ├── e1_aq1_cross_genre_popularity.png  # Task E AQ1 cross-genre vs single-genre popularity
│   ├── e2_aq2_audio_popularity_by_genre.png # Task E AQ2 correlation heatmap across 6 genres + Global
│   ├── e3_aq3_temporal_audio_trends.png   # Task E AQ3 duration, loudness & acousticness across decades
│   └── e4_preprocessing_impact_eda.png    # Task E impact of C5 deduplication & partial-date decisions
└── presentation/
    └── FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf  # Final 14-slide PDF deck for submission
```

---

## 4. Methodology Summary (Tasks A–F)

- **Task A ([`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb)):** Identifikasi unit observasi (_track-playlist entry_), inspeksi struktur & tipe variabel, pembuatan kamus data, diagram alur persiapan data ([`figures/a6_workflow_diagram.png`](figures/a6_workflow_diagram.png)), dan perumusan 3 pertanyaan analitis (AQ1–AQ3).
- **Task B ([`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb)):** Audit missingness (`5` baris metadata kosong), duplikat (`0` exact; `582` duplikat `(track_id, playlist_id)`), format tanggal campuran (`YYYY-MM-DD`, `YYYY-MM`, `YYYY`), pelanggaran aturan domain (`1` `tempo=0`, `6` `loudness > 0 dB`), deteksi outlier IQR + boxplot, penyusunan [`reports/quality_issue_log.csv`](reports/quality_issue_log.csv), dan 4 indikator kualitas data kuantitatif ([`figures/b6_quality_assessment_summary.png`](figures/b6_quality_assessment_summary.png)).
- **Task C ([`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb)):**
  - **C1 (Missing Data):** Evaluasi _drop vs placeholder_ pada 5 baris metadata hilang + eksperimen missingness terkontrol (`10%` MCAR & MAR pada `loudness`) membandingkan _Global Median_, _Subgenre Median_, dan _IterativeImputer (MICE)_ (`MICE` unggul: MAE `1.59`/`1.66 dB`, $R^2$ `0.523`/`0.492`, KS `0.091`/`0.131`).
  - **C2 (Cleaning & Standardization):** Normalisasi `1.257` entri teks `playlist_name` (spasi ganda & karakter tersembunyi Unicode), penghapusan `5` baris metadata hilang, deduplikasi `582` pasangan `(track_id, playlist_id)`, ekstraksi tanggal multi-granularitas, penanganan `tempo=0` menjadi `NaN` + flagging outlier, serta konversi tipe kategorikal.
  - **C3 (Transformation):** 6 operasi transformasi (normalisasi string, fitur temporal, konstruksi fitur domain & kuadran mood, z-score scaling + tabel _Before vs After_, agregasi genre/dekade, serta filtering & ranking).
  - **C4 (Integration):** Konstruksi dan penggabungan tervalidasi (`m:1`) dari `track_exposure_summary` (`28.352 × 7`) dan `subgenre_audio_baseline` (`24 × 11`) menghasilkan `df_clean` (`32.246 × 64`) dan `df_tracks` (`28.352 × 55`).
  - **C5 (Sensitivity Analysis):** Evaluasi dampak strategi deduplikasi (AQ1), perlakuan outlier/boundary (AQ2), dan pembuangan tanggal parsial terhadap bias historis dekade 1950s–1980s (AQ3).
- **Task D ([`src/validation.py`](src/validation.py), [`src/pipeline.py`](src/pipeline.py), Bagian 1 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb)):**
  - **Automated Validation (`VAL-01`–`VAL-10`):** Memverifikasi skema kolom (`64` & `55`), kecocokan tipe numerik/boolean/integer/kategorikal, nol missing pada metadata/identifier inti, batas domain audio & tahun rilis (`[1950, 2020]`), keunikan kunci `(track_id, playlist_id)` dan `track_id` (`28.352`), konsistensi formula fitur turunan, integritas penggabungan (`32.246` & `28.352`), kebersihan teks/Unicode, dan imutabilitas data mentah (`32.833 × 23`) — seluruh `10/10` cek berstatus `PASS` di [`reports/validation_results.csv`](reports/validation_results.csv).
  - **Before-vs-After Quality Comparison:** Membandingkan 8 indikator kualitas kuantitatif pada [`reports/quality_comparison.csv`](reports/quality_comparison.csv) dan [`figures/d_quality_before_after.png`](figures/d_quality_before_after.png) (_composite-key uniqueness_ `98.23% -> 100.00%`, _temporal parseability_ `94.26% -> 100.00%`, _text cleanliness_ `96.17% -> 100.00%`, _categorical typing_ `0.00% -> 100.00%`).
- **Task E (Bagian 2 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb)):** Analisis eksploratif untuk menjawab AQ1–AQ3, evaluasi dampak langsung keputusan preprocessing C5 terhadap hasil EDA ([`figures/e4_preprocessing_impact_eda.png`](figures/e4_preprocessing_impact_eda.png)), serta pembahasan batasan studi dan potensi bias.
- **Task F ([`reports/final_report.md`](reports/final_report.md), [`notebooks/05_kaggle_publication.ipynb`](notebooks/05_kaggle_publication.ipynb), [`presentation/`](presentation/)):** Penyusunan laporan akhir proyek lengkap, kompilasi notebook publikasi Kaggle end-to-end (`74` sel tereksekusi penuh), dokumentasi repositori publik, serta penyusunan slide presentasi final (`14` slide: 12 slide inti + 2 slide _backup_ Q&A).

---

## 5. Key Findings (AQ1–AQ3)

| Pertanyaan Analitis                    | Temuan Berbasis Bukti                                                                                                                                                                  | Ringkasan Statistik & Bukti                                                                                                                                                                                                                                                                                                            |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AQ1 — Cross-Genre Exposure**         | Lagu _cross-genre_ (`5.4%`, `n=1.532`) jauh lebih populer dibandingkan _single-genre_, dengan kenaikan monoton seiring bertambahnya jumlah genre.                                      | Median `69.0` vs `41.0` (mean `62.36` vs `38.02`); Mann-Whitney $p < 10^{-300}$ ($r_{rb} = +0.5923$); Kruskal-Wallis $H = 1.567,29$ naik hingga median `87.0` pada `4+` genre ([`eda_summary_aq1_cross_genre.csv`](reports/eda_summary_aq1_cross_genre.csv)).                                                                          |
| **AQ2 — Audio Features vs Popularity** | Hubungan 9 fitur audio dengan popularitas bersifat **heterogen antar-genre** dan mengalami pembalikan arah yang tersamarkan di agregat global.                                         | `loudness` terkuat di `latin` ($\rho = +0.229$); `danceability` kuat di `rap` ($\rho = +0.169$) & `pop` ($\rho = +0.102$) tapi nol di `edm` ($\rho = +0.003$); `valence` positif di `edm` ($\rho = +0.115$) namun negatif di `r&b` ($\rho = -0.136$) ([`eda_summary_aq2_correlations.csv`](reports/eda_summary_aq2_correlations.csv)). |
| **AQ3 — Temporal Audio Trends**        | Terkonfirmasi pola _loudness war_, pemendekan durasi era _streaming_, serta penurunan lalu _rebound_ moderat pada `acousticness` lintas dekade (`1960s`–`2020s`; `1950s` hanya `n=3`). | Median `loudness` naik `-9.45 dB` (`1960s`) → `-5.88 dB` (`2010s`); median durasi turun `4.36` mnt (`1990s`) → `3.15` mnt (`2020s`); median `acousticness` `0.291` (`1960s`) → `0.062` (`1990s`) → `0.120` (`2020s`) ([`eda_summary_aq3_decades.csv`](reports/eda_summary_aq3_decades.csv)).                                           |
| **Dampak Preprocessing**               | Keputusan deduplikasi dan parsing tanggal multi-granularitas secara langsung menjaga akurasi temuan EDA.                                                                               | Tanpa deduplikasi track-level, mean popularitas _cross-genre_ terinflasi `62.36 -> 65.51`; pembuangan tanggal parsial akan menghapus `23.8%–33.3%` sampel `1950s–1980s` ([`figures/e4_preprocessing_impact_eda.png`](figures/e4_preprocessing_impact_eda.png)).                                                                        |

---

## 6. Reproducibility Instructions

1. Clone repository dan masuk ke direktori proyek:
   ```bash
   git clone https://github.com/efanmenuliskode/final-project-data-wrangling-016-032.git
   cd final-project-data-wrangling-016-032
   ```
2. Instal seluruh dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan pipeline end-to-end berbasis _relative path_ dari `spotify_songs.csv` (menghasilkan seluruh dataset terproses, laporan validasi `10/10 PASS`, tabel perbandingan kualitas, dan grafik `d_quality_before_after.png`):
   ```bash
   python src/pipeline.py
   ```
4. Untuk menelusuri seluruh tahapan analisis di Jupyter Notebook, jalankan secara berurutan:
   - [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) — Task A
   - [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb) — Task B
   - [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb) — Task C
   - [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb) — Task D & E (atau eksekusi ulang dengan `python -m nbconvert --to notebook --execute --inplace notebooks/04_validation_eda.ipynb`)
   - [`notebooks/05_kaggle_publication.ipynb`](notebooks/05_kaggle_publication.ipynb) — Task F (Notebook Publikasi Kaggle End-to-End)

---

## 7. Public Deliverables & Publication Links

- **GitHub Repository (Public):** https://github.com/efanmenuliskode/final-project-data-wrangling-016-032
- **Published Kaggle Notebook:** https://www.kaggle.com/code/evvnnn/05-kaggle-publication?scriptVersionId=379319737 (sumber notebook lokal: [`notebooks/05_kaggle_publication.ipynb`](notebooks/05_kaggle_publication.ipynb))
- **Final Project Report:** [`reports/final_report.md`](reports/final_report.md)
- **Final Presentation Slides (PDF):** [`presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf`](presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf)

---

## 8. Member Contributions (Weeks 13–16 — Tasks A–F)

- **Evan Rakadani Tsaqif (`5052251016`):** Task A (Data Gathering, Profiling, Data Dictionary, Analytical Questions, Workflow Diagram A6) & Task B (Data Quality Assessment, Audit Rules, Outlier Detection, Initial `quality_issue_log.csv`, Quantitative DQ Indicators & B6 chart) pada [`notebooks/01_data_understanding.ipynb`](notebooks/01_data_understanding.ipynb) dan [`notebooks/02_quality_assessment.ipynb`](notebooks/02_quality_assessment.ipynb); Task E (Exploratory Data Analysis AQ1–AQ3, uji non-parametrik & korelasi lintas genre, analisis tren dekade, dampak sensitivitas C5, dan interpretasi/batasan) pada Bagian 2 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb); serta Shared Task F (kompilasi [`notebooks/05_kaggle_publication.ipynb`](notebooks/05_kaggle_publication.ipynb), peninjauan [`reports/final_report.md`](reports/final_report.md), dan presentasi final).
- **Zefanya Zachary Soelistiono (`5052251032`):** Task C (Missing-Data Comparison & Controlled Experiment, Cleaning & Standardization, Feature Transformation, Derived-Table Integration, Sensitivity Analysis) pada [`notebooks/03_cleaning_transformation.ipynb`](notebooks/03_cleaning_transformation.ipynb); Task D (Automated Validation Suite `VAL-01`–`VAL-10`, Before-vs-After Quality Comparison, dan Reproducible Pipeline CLI) pada [`src/validation.py`](src/validation.py), [`src/pipeline.py`](src/pipeline.py), dan Bagian 1 [`notebooks/04_validation_eda.ipynb`](notebooks/04_validation_eda.ipynb); modularisasi kode di [`src/`](src/); serta Shared Task F (pemeliharaan dokumentasi repositori, penyusunan [`reports/final_report.md`](reports/final_report.md), dan penyusunan slide presentasi PDF).

---

## 9. Academic Integrity & AI Usage Disclosure

- Seluruh angka kualitas data, hasil validasi (`10/10 PASS`), temuan analitis, dan grafik dihasilkan langsung dari eksekusi pipeline Python pada dataset asli [`spotify_songs.csv`](spotify_songs.csv) tanpa fabrikasi.
- Kedua anggota memahami, memverifikasi, dan bertanggung jawab penuh atas seluruh kode, keputusan metodologis, serta laporan yang dikumpulkan.
- **Penggunaan Alat Bantu AI:** Alat bantu AI (_LLM coding & documentation assistants_) digunakan secara terbatas sebagai pendamping _refactoring_ modularisasi kode, peninjauan struktur dokumentasi Markdown (`README.md` & `reports/final_report.md`). Seluruh keputusan metodologis, eksekusi pipeline, dan verifikasi angka akhir dilakukan dan divalidasi langsung oleh kedua anggota kelompok.
