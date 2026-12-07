# Final Project Report — Advanced Data Wrangling: From Raw Data to Reproducible Data Products (`Spotify Genre Dataset`)

| Informasi Proyek      | Detail                                                                                                                                                                                    |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Mata Kuliah**       | Teknik Sampling dan Data Wrangling (TSDW)                                                                                                                                                 |
| **Program Studi**     | S1 Sains Data — Institut Teknologi Sepuluh Nopember (ITS)                                                                                                                                 |
| **Anggota Kelompok**  | 1. **Evan Rakadani Tsaqif** (`5052251016`)<br>2. **Zefanya Zachary Soelistiono** (`5052251032`)                                                                                           |
| **Dataset**           | Spotify Songs (`spotify_songs.csv` — TidyTuesday / `spotifyr`)                                                                                                                            |
| **GitHub Repository** | [github.com/efanmenuliskode/final-project-data-wrangling-016-032](https://github.com/efanmenuliskode/final-project-data-wrangling-016-032)                                                |
| **Kaggle Notebook**   | https://www.kaggle.com/code/evvnnn/05-kaggle-publication?scriptVersionId=379319737 (sumber notebook: [`notebooks/05_kaggle_publication.ipynb`](../notebooks/05_kaggle_publication.ipynb)) |
| **Slide Presentasi**  | [`presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf`](../presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf)                                                     |

---

## 1. Executive Summary

Dataset dunia nyata hampir selalu menyimpan masalah kualitas struktural dan semantik—mulai dari nilai hilang, duplikasi parsial akibat _scraping_, format tanggal campuran, karakter teks tak terlihat, hingga anomali domain—yang dapat mendistorsi kesimpulan analitis bila tidak ditangani secara sistematis. Proyek ini membangun pipeline _data wrangling_ **end-to-end berbasis bukti dan sepenuhnya _reproducible_** pada dataset **Spotify Songs** ([`spotify_songs.csv`](../spotify_songs.csv)), dengan menekankan transparansi keputusan metodologis, evaluasi strategi preprocessing alternatif, validasi otomatis, serta keterlacakan penuh dari data mentah hingga produk data siap analisis.

Secara garis besar, pipeline ini mentransformasi `32.833` baris × `23` kolom data mentah (_immutable_) menjadi dua dataset bersih tervalidasi:

- **Dataset Level Entri Playlist ([`data/processed/spotify_songs_cleaned.csv`](../data/processed/spotify_songs_cleaned.csv)):** `32.246` baris × `64` kolom, bebas duplikat kunci komposit `(track_id, playlist_id)`, diperkaya fitur turunan, skor z-score, dan hasil integrasi dua tabel turunan.
- **Dataset Level Lagu Unik ([`data/processed/spotify_tracks_cleaned.csv`](../data/processed/spotify_tracks_cleaned.csv)):** `28.352` baris × `55` kolom, terdeduplikasi pada `track_id` untuk mencegah bias bobot multi-playlist pada analisis lintas-genre dan temporal.

| Dimensi Evaluasi               | Hasil Utama                                                                                                                                                                                                             | Bukti Artefak                                                          |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| **Skala Transformasi**         | `32.833 × 23` → `32.246 × 64` (entri) & `28.352 × 55` (track unik)                                                                                                                                                      | [`src/pipeline.py`](../src/pipeline.py)                                |
| **Eksperimen Imputasi (C1)**   | `IterativeImputer (MICE)` unggul pada 10% MCAR & MAR (MAE `1.59` / `1.66 dB`, $R^2$ `0.523` / `0.492`, KS `0.091` / `0.131`)                                                                                            | [`c1_imputation_comparison.csv`](c1_imputation_comparison.csv)         |
| **Validasi Otomatis (Task D)** | **`10 / 10 PASS`** (`VAL-01` s.d. `VAL-10`), termasuk imutabilitas data mentah                                                                                                                                          | [`validation_results.csv`](validation_results.csv)                     |
| **Peningkatan Kualitas Data**  | _Composite-key uniqueness_ `98.23% → 100%`, _year coverage_ `94.26% → 100%`, _text cleanliness_ `96.17% → 100%`, _categorical typing_ `0% → 100%`                                                                       | [`quality_comparison.csv`](quality_comparison.csv)                     |
| **Temuan AQ1 (Cross-Genre)**   | Lagu _cross-genre_ (`5.4%`, $n=1.532$) jauh lebih populer (median `69.0` vs `41.0`; naik hingga `87.0` pada `4+` genre; $p < 10^{-300}$)                                                                                | [`eda_summary_aq1_cross_genre.csv`](eda_summary_aq1_cross_genre.csv)   |
| **Temuan AQ2 (Audio × Genre)** | Hubungan fitur audio dengan popularitas bersifat **heterogen antar-genre** (mis. `loudness` terkuat di `latin` $\rho=+0.229$; `valence` berbalik tanda antara `edm` $\rho=+0.115$ dan `r&b` $\rho=-0.136$)              | [`eda_summary_aq2_correlations.csv`](eda_summary_aq2_correlations.csv) |
| **Temuan AQ3 (Tren Dekade)**   | Terkonfirmasi pola _loudness war_ (`-9.45 → -5.88 dB` dari `1960s` ke `2010s`), pemendekan durasi era streaming (`4.36 → 3.15` menit dari `1990s` ke `2020s`), dan pola _rebound_ `acousticness` (`0.29 → 0.06 → 0.12`) | [`eda_summary_aq3_decades.csv`](eda_summary_aq3_decades.csv)           |

---

## 2. Introduction, Dataset Description & Analytical Questions (Task A)

### 2.1 Sumber Dataset & Struktur Observasi

Dataset diambil dari [Final Project Dataset Repository (Spotify Genre Dataset)](https://github.com/neni1705/FinalProject_DataWrangling-DS-ITS/tree/488de37a5a559275194d62baa48812ce69d2307c/Dataset), yang bersumber dari proyek **TidyTuesday** (ekstraksi Spotify Web API melalui paket R `spotifyr`, dokumentasi hulu di [`readmespotify_dataset.md`](../readmespotify_dataset.md)). File asli [`spotify_songs.csv`](../spotify_songs.csv) dipertahankan secara utuh (_read-only / immutable_) di akar repositori dengan fungsi pemuat `load_raw_spotify()` di [`src/cleaning.py`](../src/cleaning.py) yang juga mendukung _fallback_ otomatis ke `data/raw/spotify_songs.csv`.

Hasil _profiling_ awal pada [`notebooks/01_data_understanding.ipynb`](../notebooks/01_data_understanding.ipynb) menunjukkan struktur berikut:

- **Jumlah File & Dimensi Mentah:** `1` berkas CSV berukuran `32.833` baris × `23` kolom.
- **Unit Observasi:** **_Track-playlist entry_** (satu baris merepresentasikan kemunculan satu lagu pada satu playlist tertentu).
- **Kardinalitas Entitas & Relasi:**
  - `28.356` `track_id` unik (satu lagu dapat muncul di lebih dari satu playlist maupun lebih dari satu genre).
  - `22.545` `track_album_id` unik.
  - `471` `playlist_id` unik yang dikelompokkan ke dalam `6` `playlist_genre` (`edm`, `latin`, `pop`, `r&b`, `rap`, `rock`) dan `24` `playlist_subgenre`.

Pemahaman atas unit observasi ini bersifat krusial: analisis pada level **entri playlist** relevan untuk perbandingan karakteristik audio di dalam masing-masing genre (**AQ2**), sedangkan analisis popularitas lintas-genre (**AQ1**) dan evolusi historis lintas dekade (**AQ3**) wajib dilakukan pada level **lagu unik** agar lagu viral yang tampil di banyak playlist tidak terhitung berulang kali.

### 2.2 Kamus Data (_Data Dictionary_)

Ringkasan lengkap `23` variabel mentah terdokumentasi di [`reports/data_dictionary.csv`](data_dictionary.csv):

| Variabel                   | Tipe Mentah | Rentang / Nilai yang Diharapkan                                      | Deskripsi                                              |
| -------------------------- | ----------- | -------------------------------------------------------------------- | ------------------------------------------------------ |
| `track_id`                 | `character` | String alfanumerik 22 karakter (non-null)                            | ID unik lagu Spotify                                   |
| `track_name`               | `character` | String teks tidak kosong                                             | Judul lagu                                             |
| `track_artist`             | `character` | String teks tidak kosong                                             | Nama artis/penyanyi                                    |
| `track_popularity`         | `double`    | Numerik `[0, 100]`                                                   | Skor popularitas lagu (semakin tinggi semakin populer) |
| `track_album_id`           | `character` | String alfanumerik 22 karakter (non-null)                            | ID unik album                                          |
| `track_album_name`         | `character` | String teks tidak kosong                                             | Nama album                                             |
| `track_album_release_date` | `character` | `YYYY-MM-DD` (atau parsial `YYYY-MM` / `YYYY`)                       | Tanggal rilis album                                    |
| `playlist_name`            | `character` | String teks tidak kosong                                             | Nama playlist sumber                                   |
| `playlist_id`              | `character` | String alfanumerik 22 karakter (non-null)                            | ID unik playlist                                       |
| `playlist_genre`           | `character` | 6 kategori huruf kecil (`edm`, `latin`, `pop`, `r&b`, `rap`, `rock`) | Genre utama playlist                                   |
| `playlist_subgenre`        | `character` | 24 kategori huruf kecil                                              | Subgenre playlist                                      |
| `danceability`             | `double`    | Kontinu `[0.0, 1.0]`                                                 | Kesesuaian ritme/tempo lagu untuk menari               |
| `energy`                   | `double`    | Kontinu `[0.0, 1.0]`                                                 | Ukuran persepsi intensitas dan aktivitas audio         |
| `key`                      | `double`    | Integer `[-1, 11]` (`-1` = tidak terdeteksi, `0` = C, ..., `11` = B) | Estimasi _pitch class_ nada dasar                      |
| `loudness`                 | `double`    | Kontinu, tipikal `[-60.0, 0.0]` dB                                   | Rata-rata kekerasan suara dalam desibel (dB)           |
| `mode`                     | `double`    | Biner `{0, 1}` (`1` = Mayor, `0` = Minor)                            | Modalitas tangga nada                                  |
| `speechiness`              | `double`    | Kontinu `[0.0, 1.0]`                                                 | Proporsi kata-kata terucap (_spoken words_)            |
| `acousticness`             | `double`    | Kontinu `[0.0, 1.0]`                                                 | Tingkat keyakinan apakah lagu bersifat akustik         |
| `instrumentalness`         | `double`    | Kontinu `[0.0, 1.0]`                                                 | Prediksi ketiadaan vokal pada lagu                     |
| `liveness`                 | `double`    | Kontinu `[0.0, 1.0]`                                                 | Deteksi kehadiran audiens / rekaman langsung           |
| `valence`                  | `double`    | Kontinu `[0.0, 1.0]`                                                 | Tingkat kepositifan/keceriaan nuansa musikal           |
| `tempo`                    | `double`    | Numerik positif `> 0` BPM                                            | Estimasi tempo dalam _beats per minute_ (BPM)          |
| `duration_ms`              | `double`    | Integer positif `> 0` ms                                             | Durasi lagu dalam milidetik                            |

### 2.3 Tiga Pertanyaan Analitis (AQ1–AQ3)

1. **AQ1 — _Cross-Genre Exposure vs Track Popularity_:** Apakah lagu yang muncul di lebih dari satu `playlist_genre` memiliki rata-rata dan median `track_popularity` yang lebih tinggi secara signifikan dibandingkan lagu yang eksklusif di satu genre?
2. **AQ2 — _Audio Features vs Track Popularity Across Genres_:** Apakah hubungan antara fitur audio (`danceability`, `energy`, `valence`, `acousticness`, `duration_ms`, serta diperluas pada Task E menjadi 9 fitur termasuk `loudness`, `instrumentalness`, `speechiness`, `tempo`) dengan `track_popularity` bersifat seragam secara global atau berbeda (heterogen) di tiap `playlist_genre`?
3. **AQ3 — _Temporal Audio Trends Across Decades_:** Bagaimana pergeseran karakteristik durasi lagu (`duration_ms`), tingkat kekerasan suara (`loudness`), dan karakter akustik (`acousticness`) berdasarkan tahun/dekade rilis (`track_album_release_date`)?

### 2.4 Diagram Alur Persiapan Data (_Workflow Diagram_)

Alur kerja menyeluruh dari inspeksi mentah (Task A), audit kualitas (Task B), pembersihan & integrasi (Task C), hingga validasi & analisis eksploratif (Tasks D–E) diilustrasikan pada gambar berikut:

![Diagram Alur Persiapan Data — Dataset Lagu Spotify](../figures/a6_workflow_diagram.png)

---

## 3. Data Quality Assessment (Task B)

Audit kualitas data dilaksanakan secara sistematis pada [`notebooks/02_quality_assessment.ipynb`](../notebooks/02_quality_assessment.ipynb) (dengan fungsi modular di [`src/quality_assessment.py`](../src/quality_assessment.py)) mencakup lebih dari enam dimensi kualitas: _completeness_, _uniqueness_ (exact & composite-key), _consistency_ (format tanggal & teks), _validity_ (aturan domain audio), _outliers_ (metode $1.5 \times \text{IQR}$), dan _type conformity_.

### 3.1 Ringkasan Log Masalah Kualitas (`quality_issue_log.csv`)

Seluruh temuan beserta bukti empiris, klasifikasi **Error Sejati vs Observasi Ekstrem Valid**, dan keputusan akhir dirangkum dari [`reports/quality_issue_log.csv`](quality_issue_log.csv):

| Variabel / Ruang Lingkup                         | Pola / Nilai Mencurigakan                                                           | Klasifikasi                                         | Bukti Kuantitatif                                                                                             | Keputusan Akhir (Task C)                                                                                                                    |
| ------------------------------------------------ | ----------------------------------------------------------------------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `track_name`, `track_artist`, `track_album_name` | `NaN` muncul bersamaan pada ketiga kolom di baris yang sama                         | **Error Sejati** (_Missing_)                        | `5` baris (`0.02%`); `track_id`: `69gRFGOWY9OMpFJgFol1u0`, `5cjecvX0CmC9gK0Laf5EMQ`, `5TTzhRSWQS4Yu8xTgAuq6D` | **Drop `5` baris** (C1/C2.2); mustahil diimputasi akurat                                                                                    |
| Seluruh kolom (_exact row_)                      | Pengecekan baris identik 100%                                                       | _Duplicate (Exact)_                                 | `0` baris (`0.0%`)                                                                                            | Diverifikasi `0` exact duplicate (seluruh baris dipertahankan)                                                                              |
| `(track_id, playlist_id)`                        | Kombinasi sama muncul ganda pada `playlist_subgenre` berbeda                        | **Error Struktural** (_Scraping Overlap_)           | `582` pasangan duplikat (`1.114` baris terlibat pada `8` playlist)                                            | **Deduplikasi `keep_first`** + simpan daftar subgenre di `playlist_subgenres_in_entry`; buat pula `df_tracks` (`28.352` track unik)         |
| `playlist_name` & kolom teks                     | Spasi ganda beruntun & karakter Unicode tak terlihat (`\u200b`, `\u200f`, `\u200d`) | **Error Format** (_Inconsistent Formatting_)        | `1.257` baris (`3.83%`) di `playlist_name`                                                                    | **Normalisasi Unicode & _whitespace_** di seluruh kolom metadata teks (C2.1)                                                                |
| `track_album_release_date`                       | Format campuran `YYYY-MM-DD`, `YYYY-MM`, dan `YYYY` bertipe `object`                | _Inconsistent / Mixed Granularity_                  | `1.886` baris non-10-karakter (`5.74%`): `1.855` `YYYY` + `31` `YYYY-MM`                                      | **Multi-granularity parsing** (`release_year`, `release_month`, `release_decade`, `release_date_precision`) menjaga `100%` cakupan historis |
| `tempo`                                          | Nilai `tempo = 0` BPM (seluruh fitur audio lain 0 pada lagu 4 detik)                | **Error Sejati** (_Invalid Domain_)                 | `1` baris (`0.003%`); `track_id`: `51w6nRCU68klqNfYaaVP2j` (`duration_ms = 4000`)                             | Ubah ke `NaN` & tandai `is_invalid_tempo = True` (C2.5)                                                                                     |
| `loudness`                                       | Nilai `loudness > 0` dB (`+0.13` s.d. `+1.275` dB)                                  | **Valid Ekstrem / Clipping** (_Boundary Violation_) | `6` baris (`0.02%`); mis. `0jsbEBnXWgHLkvjV49vYVG` (`+0.551 dB`)                                              | **Dipertahankan + flag** `is_loudness_above_0db`; dampak diuji pada C5 (`Δr = 0.0000`)                                                      |
| `duration_ms` & fitur audio                      | Nilai di luar batas $1.5 \times \text{IQR}$                                         | **Valid Ekstrem** (_Domain Outlier_)                | `1.384` baris (`4.22%`) pada `duration_ms` mentah                                                             | **Dipertahankan + flag** `is_duration_iqr_outlier`; analisis gunakan median & IQR                                                           |
| `key`, `mode`                                    | Disimpan sebagai `int64` padahal merepresentasikan kategori musikal                 | **Error Tipe** (_Incorrect Data Type_)              | `key=int64`, `mode=int64`                                                                                     | Konversi ke `category` + pemetaan label musikal (`key_label`, `mode_label`)                                                                 |

### 3.2 Indikator Kualitas Data Awal (_Baseline_)

Empat indikator kualitas awal menunjukkan bahwa meskipun kelengkapan sel (`99.998%`, dibulatkan `100.00%` pada grafik ringkas), keunikan baris persis (`100.00%`), dan validitas domain audio (`99.98%`) terlihat tinggi di permukaan, terdapat masalah signifikan pada konsistensi format tanggal (`94.26%`), duplikasi kunci komposit (`98.23%`), kebersihan teks (`96.17%`), dan tipe kategorikal semantik (`0.00%`).

![Ringkasan Audit Kualitas Data Awal — Task B6](../figures/b6_quality_assessment_summary.png)

**Prinsip Triase Kualitas:** Membedakan secara tegas antara _true data errors_ (yang diperbaiki secara deterministik) dan _valid domain extremes_ (yang dipertahankan dengan _boolean flags_ serta dianalisis memakai statistik non-parametrik) menjadi fondasi untuk mencegah bias penghapusan data (_selection bias_).

---

## 4. Data Cleaning, Transformation, Integration & Sensitivity Analysis (Task C)

Seluruh prosedur Task C dirancang pada [`notebooks/03_cleaning_transformation.ipynb`](../notebooks/03_cleaning_transformation.ipynb) dan dimodularisasi ke [`src/cleaning.py`](../src/cleaning.py) serta [`src/transformation.py`](../src/transformation.py).

### 4.1 Missing-Data Treatment & Controlled Experiment (C1)

1. **Missing Aktual (`5` baris metadata teks — `0.02%`):** Dibandingkan strategi _listwise deletion (drop)_ vs imputasi _placeholder_ (`"Unknown"`). Dipilih **Drop (`5` baris)** karena ketiga kolom identitas (`track_name`, `track_artist`, `track_album_name`) kosong bersamaan sehingga tidak dapat direkonstruksi secara akurat dari fitur audio, sementara proporsinya sangat kecil (`< 0.02%`) sehingga tidak menimbulkan bias sampel.
2. **Eksperimen Missingness Terkontrol (`10%` MCAR & MAR pada `loudness`):** Karena fitur numerik tidak memiliki nilai hilang aktual, dilakukan eksperimen terkontrol tanpa memodifikasi data mentah untuk mengevaluasi tiga metode imputasi: _Global Median_, _Subgenre Median_, dan _IterativeImputer (MICE)_ berbasis fitur audio terkait. Hasil dari [`reports/c1_imputation_comparison.csv`](c1_imputation_comparison.csv):

| Mekanisme      | Metode Imputasi             |     MAE (dB) |    RMSE (dB) |        $R^2$ | Std Ratio (Pred/True) | KS Statistic | KS p-value |
| -------------- | --------------------------- | -----------: | -----------: | -----------: | --------------------: | -----------: | ---------: |
| **MCAR (10%)** | Global Median               |     `2.2842` |     `3.1102` |    `-0.0457` |              `0.0000` |     `0.5107` |      `0.0` |
| **MCAR (10%)** | Subgenre Median             |     `2.1207` |     `2.9116` |     `0.0835` |              `0.3502` |     `0.2715` |      `0.0` |
| **MCAR (10%)** | **IterativeImputer (MICE)** | **`1.5878`** | **`2.1001`** | **`0.5232`** |          **`0.7093`** | **`0.0914`** |      `0.0` |
| **MAR (10%)**  | Global Median               |     `2.4287` |     `3.3926` |    `-0.2115` |              `0.0000` |     `0.6408` |      `0.0` |
| **MAR (10%)**  | Subgenre Median             |     `2.2452` |     `3.1531` |    `-0.0464` |              `0.3345` |     `0.3059` |      `0.0` |
| **MAR (10%)**  | **IterativeImputer (MICE)** | **`1.6584`** | **`2.1971`** | **`0.4919`** |          **`0.6609`** | **`0.1313`** |      `0.0` |

![Perbandingan Strategi Imputasi — Eksperimen Missingness Terkontrol C1](../figures/c1_imputation_comparison.png)

**Evaluasi & Pemilihan Metode:** `IterativeImputer (MICE)` secara konsisten mengungguli kedua metode median di seluruh metrik evaluasi (RMSE turun hingga `32%–35%`, $R^2$ meningkat hingga `0.523`, dan preservasi bentuk distribusi jauh lebih baik dengan KS `0.091–0.131` dibanding `point mass` pada Global Median dengan KS `0.511–0.641`). Oleh karena itu, MICE direkomendasikan sebagai strategi imputasi numerik standar bila di masa mendatang ditemukan nilai hilang pada fitur audio kontinu.

### 4.2 Cleaning & Standardization (C2)

Enam langkah pembersihan terjustifikasi diterapkan secara berurutan di [`src/cleaning.py`](../src/cleaning.py):

1. **Normalisasi Teks (`C2.1`):** Menghapus karakter kontrol/Unicode tak terlihat (`\u200b`, `\u200f`, `\u200d`), memangkas _leading/trailing whitespace_, dan mereduksi spasi beruntun (`1.257` entri `playlist_name` ternormalisasi).
2. **Penanganan Metadata Hilang (`C2.2`):** Menghapus `5` baris tanpa `track_name`, `track_artist`, dan `track_album_name` (`32.833 → 32.828` baris).
3. **Deduplikasi Kunci Komposit (`C2.3`):** Menyelesaikan `582` pasangan duplikat `(track_id, playlist_id)` menggunakan `keep_first` sembari mempertahankan seluruh daftar subgenre pada kolom baru `playlist_subgenres_in_entry` (`32.828 → 32.246` baris).
4. **Ekstraksi Tanggal Multi-Granularitas (`C2.4`):** Mem-parsing tanggal campuran menjadi `release_year`, `release_month`, `release_decade`, `release_date_precision`, dan `release_date_dt` (untuk format penuh `YYYY-MM-DD`) sehingga `100%` cakupan tahun rilis terjaga.
5. **Penanganan Anomali & Flagging (`C2.5`):** Mengubah `1` nilai invalid `tempo = 0` BPM menjadi `NaN` disertai flag `is_invalid_tempo`, serta menambahkan flag non-destruktif (`is_loudness_above_0db`, `is_duration_iqr_outlier`, dan flag audit lain) tanpa membuang observasi valid ekstrem.
6. **Konversi Tipe Kategorikal (`C2.6`):** Mengubah `key`, `mode`, `playlist_genre`, `playlist_subgenre`, `release_date_precision`, `release_decade`, dan kolom label turunan ke tipe `category` pandas.

### 4.3 Feature Transformation (C3)

Enam operasi transformasi utama diterapkan melalui [`src/transformation.py`](../src/transformation.py):

1. **String Normalization:** Pembersihan dan standarisasi seluruh teks metadata.
2. **Date/Time Transformation:** Pembentukan `release_year`, `release_month`, `release_decade`, `release_date_precision`, dan `album_age_years` (relatif terhadap tahun snapshot `2020`).
3. **Domain & Mood Feature Construction:** Pembentukan `duration_min`, `key_label`, `mode_label`, indikator kuadran mood berbasis `energy` × `valence`, serta rasio/indikator popularitas.
4. **Z-Score Scaling (`10` Fitur Audio):** Standarisasi (`mean = 0.0`, `std = 1.0`) agar profil audio lintas genre dapat dibandingkan pada skala seragam ([`reports/c3_before_after_scaling.csv`](c3_before_after_scaling.csv)):

| Fitur Audio        |  Raw Mean |  Raw Std | Raw Range         | Z-Score Mean | Z-Score Std | Z-Score Range    |
| ------------------ | --------: | -------: | ----------------- | -----------: | ----------: | ---------------- |
| `danceability`     |   `0.655` |  `0.145` | `[0.00, 0.98]`    |       `0.00` |      `1.00` | `[-4.51, 2.26]`  |
| `energy`           |   `0.699` |  `0.181` | `[0.00, 1.00]`    |       `0.00` |      `1.00` | `[-3.87, 1.67]`  |
| `loudness`         |  `-6.728` |  `2.993` | `[-46.45, 1.27]`  |       `0.00` |      `1.00` | `[-13.27, 2.67]` |
| `speechiness`      |   `0.107` |  `0.102` | `[0.00, 0.92]`    |       `0.00` |      `1.00` | `[-1.06, 7.98]`  |
| `acousticness`     |   `0.175` |  `0.219` | `[0.00, 0.99]`    |       `0.00` |      `1.00` | `[-0.80, 3.74]`  |
| `instrumentalness` |   `0.084` |  `0.224` | `[0.00, 0.99]`    |       `0.00` |      `1.00` | `[-0.38, 4.06]`  |
| `liveness`         |   `0.190` |  `0.155` | `[0.00, 1.00]`    |       `0.00` |      `1.00` | `[-1.23, 5.21]`  |
| `valence`          |   `0.512` |  `0.233` | `[0.00, 0.99]`    |       `0.00` |      `1.00` | `[-2.20, 2.06]`  |
| `tempo`            | `120.931` | `26.934` | `[35.48, 239.44]` |       `0.00` |      `1.00` | `[-3.17, 4.40]`  |
| `duration_min`     |   `3.765` |  `0.998` | `[0.07, 8.63]`    |       `0.00` |      `1.00` | `[-3.70, 4.87]`  |

5. **Grouping & Aggregation:** Agregasi sidik jari audio per genre dan tren per dekade.
6. **Filtering & Ranking:** Pemeringkatan lagu lintas-genre dan perbandingan terhadap baseline subgenre.

![Sidik Jari Z-Score Fitur Audio Lintas 6 Genre — C3](../figures/c3_genre_zscore_heatmap.png)

### 4.4 Data Integration (C4)

Karena dataset sumber berbentuk tabel tunggal, dibentuk dan diintegrasikan **dua tabel turunan yang saling terkait secara logis** menggunakan penggabungan tervalidasi `many-to-one (m:1)` dengan `0` _merge nulls_:

1. **[`data/interim/track_exposure_summary.csv`](../data/interim/track_exposure_summary.csv) (`28.352 × 7`):** Mengagregasi paparan setiap `track_id` (`track_genre_count`, `track_playlist_count`, `is_cross_genre`, daftar genre) untuk menjawab **AQ1**.
2. **[`data/interim/subgenre_audio_baseline.csv`](../data/interim/subgenre_audio_baseline.csv) (`24 × 11`):** Menghitung baseline median popularitas dan fitur audio per `playlist_subgenre` untuk menghasilkan fitur kontekstual `popularity_vs_subgenre_median`.

Integrasi kedua tabel turunan menghasilkan dua produk data bersih akhir:

- [`data/processed/spotify_songs_cleaned.csv`](../data/processed/spotify_songs_cleaned.csv) (`32.246 × 64`)
- [`data/processed/spotify_tracks_cleaned.csv`](../data/processed/spotify_tracks_cleaned.csv) (`28.352 × 55`)

### 4.5 Sensitivity Analysis (C5)

Tiga analisis sensitivitas dilakukan untuk menguji ketahanan kesimpulan analitis terhadap pilihan keputusan preprocessing:

**1. Sensitivitas Deduplikasi pada AQ1 ([`reports/c5_sensitivity_aq1_dedup.csv`](c5_sensitivity_aq1_dedup.csv)):**

| Varian Dataset                                     |      N Baris | Single-Genre Mean | Cross-Genre Mean | Selisih Mean | Single Median | Cross Median | Mann-Whitney $p$ |
| -------------------------------------------------- | -----------: | ----------------: | ---------------: | -----------: | ------------: | -----------: | ---------------: |
| A. Pre-Dedup Entries (All)                         |     `32.828` |           `38.81` |          `65.51` |     `+26.70` |        `42.0` |       `71.0` |       `< 1e-300` |
| B. Clean Entries (Within-Playlist Dedup)           |     `32.246` |           `39.01` |          `65.50` |     `+26.49` |        `42.0` |       `72.0` |       `< 1e-300` |
| **C. Unique Tracks (Track-Level Dedup — Dipilih)** | **`28.352`** |       **`38.02`** |      **`62.36`** | **`+24.34`** |    **`41.0`** |   **`69.0`** |   **`< 1e-300`** |

**2. Sensitivitas Penanganan Outlier pada AQ2 ([`reports/c5_sensitivity_aq2_outliers.csv`](c5_sensitivity_aq2_outliers.csv)):**

| Strategi Outlier                              |      N Baris | Loudness Mean (SD)   | Duration Mean mnt (SD) | Corr(`loudness`, pop) | Corr(`duration_min`, pop) | Corr(`energy`, pop) |
| --------------------------------------------- | -----------: | -------------------- | ---------------------- | --------------------: | ------------------------: | ------------------: |
| **A. Retain Flagged (Default — Dipilih)**     | **`32.246`** | **`-6.728 (2.993)`** | **`3.765 (0.998)`**    |          **`0.0607`** |             **`-0.1399`** |       **`-0.1009`** |
| B. Clip Loudness ≤ 0 & Winsorize Durasi 1–99% |     `32.246` | `-6.728 (2.993)`     | `3.762 (0.964)`        |              `0.0607` |                 `-0.1429` |           `-0.1009` |
| C. Drop Loudness > 0, Tempo = 0 & IQR Durasi  |     `30.872` | `-6.643 (2.935)`     | `3.656 (0.787)`        |              `0.0529` |                 `-0.1093` |           `-0.1012` |

**3. Sensitivitas Pembuangan Tanggal Parsial pada AQ3 ([`reports/c5_sensitivity_aq3_dates.csv`](c5_sensitivity_aq3_dates.csv)):**

| Dekade Rilis | N (Multi-Granularity) | N (Strict `YYYY-MM-DD`) | % Hilang jika Strict | $\Delta$ Median Durasi (mnt) | $\Delta$ Mean Loudness (dB) |
| ------------ | --------------------: | ----------------------: | -------------------: | ---------------------------: | --------------------------: |
| `1950s`      |                   `3` |                     `2` |         **`33.33%`** |                     `+0.115` |                    `-0.412` |
| `1960s`      |                 `172` |                   `131` |         **`23.84%`** |                     `+0.093` |                    `+0.423` |
| `1970s`      |                 `959` |                   `642` |         **`33.06%`** |                     `-0.077` |                    `+0.139` |
| `1980s`      |               `1.300` |                   `950` |         **`26.92%`** |                     `+0.040` |                    `-0.152` |
| `1990s`      |               `2.307` |                 `1.876` |             `18.68%` |                     `-0.002` |                    `+0.017` |
| `2000s`      |               `4.072` |                 `3.561` |             `12.55%` |                     `+0.004` |                    `-0.038` |
| `2010s`      |              `22.681` |                `22.456` |              `0.99%` |                     `-0.003` |                    `+0.001` |
| `2020s`      |                 `752` |                   `752` |              `0.00%` |                      `0.000` |                     `0.000` |

![Analisis Sensitivitas C5 — Deduplikasi AQ1 & Retensi Tanggal Parsial AQ3](../figures/c5_sensitivity_analysis.png)

**Intisari C5:** Kesimpulan AQ1 tetap kuat lintas seluruh skema deduplikasi, namun deduplikasi level track mencegah inflasi `+2.36` poin pada gap rata-rata. Pada AQ2, _retaining with flags_ dan _clipping/winsorizing_ menghasilkan korelasi yang nyaris identik ($\Delta r < 0.003$, bahkan `0.0000` untuk `loudness`), sedangkan membuang outlier IQR melemahkan korelasi durasi secara artifisial. Pada AQ3, parser multi-granularitas terbukti krusial karena mewajibkan `YYYY-MM-DD` ketat akan menghapus hampir sepertiga (`23.8%–33.3%`) rekaman era `1950s–1980s`.

---

## 5. Automated Data Validation & Reproducibility (Task D)

Validasi otomatis dan pengujian reproduksibilitas diimplementasikan di [`src/validation.py`](../src/validation.py), [`src/pipeline.py`](../src/pipeline.py), dan Bagian 1 [`notebooks/04_validation_eda.ipynb`](../notebooks/04_validation_eda.ipynb).

### 5.1 Automated Validation Suite (`VAL-01` s.d. `VAL-10`)

Sepuluh aturan validasi deterministik dijalankan otomatis dan seluruhnya berstatus **`PASS`** ([`reports/validation_results.csv`](validation_results.csv)):

| ID       | Kategori         | Nama Pemeriksaan                                                                 | Hasil Aktual                                                                                                              | Status   |
| -------- | ---------------- | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | -------- |
| `VAL-01` | Schema           | Keberadaan skema kolom wajib                                                     | `df_clean = 64 cols`, `df_tracks = 55 cols`                                                                               | **PASS** |
| `VAL-02` | Data Types       | Kecocokan tipe numerik, 7 boolean flag, integer year, & kategori                 | `0` error tipe / domain kategori                                                                                          | **PASS** |
| `VAL-03` | Completeness     | Nol nilai hilang pada identifier & metadata inti                                 | `df_clean = 0`, `df_tracks = 0`                                                                                           | **PASS** |
| `VAL-04` | Validity         | Batas domain audio, `key [-1,11]`, `mode {0,1}`, `tempo > 0`, `year [1950,2020]` | `0` pelanggaran aturan (`loudness > 0` ber-flag terpisah)                                                                 | **PASS** |
| `VAL-05` | Uniqueness       | Keunikan kunci komposit `(track_id, playlist_id)` di `df_clean`                  | `0` duplikat di `32.246` entri                                                                                            | **PASS** |
| `VAL-06` | Uniqueness       | Keunikan `track_id` & paritas antara `df_tracks` dan `df_clean`                  | `0` duplikat; tepat `28.352` track unik                                                                                   | **PASS** |
| `VAL-07` | Consistency      | Konsistensi deterministik formula fitur turunan                                  | `0` mismatch formula (`duration_min`, `is_cross_genre`, `album_age_years`, `tempo` flag, `popularity_vs_subgenre_median`) | **PASS** |
| `VAL-08` | Integration      | Struktur integrasi & kardinalitas tabel turunan                                  | `df_clean = 32.246`, `df_tracks = 28.352`, `exp = 28.352`, `base = 24`, `0` merge nulls                                   | **PASS** |
| `VAL-09` | Text Cleanliness | Nol spasi beruntun, _edge-whitespace_, & karakter Unicode tersembunyi            | `0` baris kotor di seluruh kolom teks                                                                                     | **PASS** |
| `VAL-10` | Immutability     | Dimensi berkas mentah `spotify_songs.csv` tidak termodifikasi                    | `(32.833, 23)` utuh                                                                                                       | **PASS** |

### 5.2 Perbandingan Indikator Kualitas Data Sebelum vs Sesudah Preprocessing

Delapan indikator kualitas kuantitatif dibandingkan sebelum dan sesudah Task C ([`reports/quality_comparison.csv`](quality_comparison.csv)):

| Metrik Kualitas                                    | Dimensi         | Before (%) | After (%) |    Delta (pp) | Catatan                                                                   |
| -------------------------------------------------- | --------------- | ---------: | --------: | ------------: | ------------------------------------------------------------------------- |
| Cell-level Completeness (Core 23 cols)             | Completeness    |  `99.9980` | `99.9999` |     `+0.0019` | 15 sel metadata hilang dihapus; 1 invalid `tempo=0` → `NaN`               |
| Core Metadata Completeness                         | Completeness    |    `99.98` |  `100.00` |       `+0.02` | `5` baris metadata kosong dihapus pada C2.2                               |
| Exact Row Uniqueness                               | Uniqueness      |   `100.00` |  `100.00` |        `0.00` | Terverifikasi `0` exact full-row duplicate                                |
| Composite-Key Uniqueness `(track_id, playlist_id)` | Uniqueness      |    `98.23` |  `100.00` |   **`+1.77`** | `582` duplikat scraping subgenre terselesaikan                            |
| Temporal Parseability / Year Coverage              | Consistency     |    `94.26` |  `100.00` |   **`+5.74`** | Parsing multi-granularitas menjaga `100%` tahun rilis                     |
| Text Format Cleanliness (`playlist_name`)          | Consistency     |    `96.17` |  `100.00` |   **`+3.83`** | `1.257` entri spasi ganda & Unicode tersembunyi dibersihkan               |
| Audio Domain Validity                              | Validity        |  `99.9787` | `99.9814` |     `+0.0027` | `1` `tempo=0` → `NaN`; `6` `loudness > 0 dB` sengaja dipertahankan + flag |
| Semantic Categorical Typing                        | Type Conformity |     `0.00` |  `100.00` | **`+100.00`** | Konversi seluruh kolom kategorikal musikal ke `category`                  |

![Perbandingan Indikator Kualitas Data Sebelum vs Sesudah Preprocessing — Task D](../figures/d_quality_before_after.png)

### 5.3 Arsitektur Reproducibility

Seluruh alur berjalan dari data mentah memakai **_relative path_** dan dependensi terdokumentasi ([`requirements.txt`](../requirements.txt)):

```bash
pip install -r requirements.txt
python src/pipeline.py
```

Satu perintah `python src/pipeline.py` menjalankan secara berurutan `src/cleaning.py` → `src/transformation.py` → `src/validation.py`, menyimpan ulang seluruh keluaran `data/interim/`, `data/processed/`, `reports/validation_results.csv`, `reports/quality_comparison.csv`, serta `figures/d_quality_before_after.png`, dan keluar dengan kode status `0` hanya apabila `10/10` validasi berstatus `PASS`.

---

## 6. Exploratory Data Analysis & Interpretation (Task E)

Analisis eksploratif dijalankan pada Bagian 2 [`notebooks/04_validation_eda.ipynb`](../notebooks/04_validation_eda.ipynb) menggunakan dataset tervalidasi untuk menjawab AQ1–AQ3 secara komprehensif. Karena `track_popularity` memiliki distribusi miring (_skewed_) dan konsentrasi nilai nol, seluruh inferensi mengutamakan statistik **non-parametrik** (median, IQR, Mann-Whitney U, Kruskal-Wallis H, dan korelasi Spearman $\rho$) disertai mean/Pearson $r$ sebagai pembanding.

### 6.1 AQ1 — Cross-Genre Exposure & Track Popularity

Hasil agregasi pada `28.352` lagu unik ([`reports/eda_summary_aq1_cross_genre.csv`](eda_summary_aq1_cross_genre.csv)):

| Pengelompokan       | Kategori                    |      N Lagu |     % Total |    Mean Pop | Median Pop | IQR (Q25–Q75)           |   % Pop = 0 | Rata-rata Playlist | Uji Statistik                           |
| ------------------- | --------------------------- | ----------: | ----------: | ----------: | ---------: | ----------------------- | ----------: | -----------------: | --------------------------------------- |
| `is_cross_genre`    | Single-Genre (1 genre)      |    `26.820` |    `94.60%` |     `38.02` |     `41.0` | `36.0` (`20–56`)        |     `9.73%` |             `1.05` | Mann-Whitney $U = 32.712.189,5$         |
| `is_cross_genre`    | **Cross-Genre (2+ genres)** | **`1.532`** | **`5.40%`** | **`62.36`** | **`69.0`** | **`24.0` (`53–77`)**    | **`0.39%`** |         **`2.60`** | **$p < 10^{-300}$, $r_{rb} = +0.5923$** |
| `track_genre_count` | 1 genre                     |    `26.820` |    `94.60%` |     `38.02` |     `41.0` | `36.0` (`20–56`)        |     `9.73%` |             `1.05` | Kruskal-Wallis $H = 1.567,29$           |
| `track_genre_count` | 2 genres                    |     `1.304` |     `4.60%` |     `60.19` |     `67.0` | `26.0` (`50–76`)        |     `0.46%` |             `2.33` | $p < 10^{-300}$, $\eta^2 = 0.0552$      |
| `track_genre_count` | 3 genres                    |       `188` |     `0.66%` |     `72.76` |     `79.0` | `17.0` (`68–85`)        |     `0.00%` |             `3.85` | Gradien monoton naik                    |
| `track_genre_count` | **4+ genres**               |    **`40`** | **`0.14%`** | **`84.03`** | **`87.0`** | **`8.25` (`84–92.25`)** | **`0.00%`** |         **`5.70`** | Sangat terkonsentrasi di puncak         |

![AQ1 — Distribusi Popularitas Single-Genre vs Cross-Genre & Gradien Jumlah Genre](../figures/e1_aq1_cross_genre_popularity.png)

**Interpretasi AQ1:** Lagu _cross-genre_ berasosiasi sangat kuat dengan popularitas lebih tinggi (selisih median **`+28.0` poin**, _effect size_ rank-biserial $r_{rb} = +0.5923$ tergolong besar). Peningkatan terjadi secara monoton hingga median `87.0` pada lagu yang hadir di `4+` genre dengan IQR menyempit drastis (`8.25`), dan hanya `0.39%` lagu _cross-genre_ yang memiliki skor popularitas nol dibandingkan `9.73%` pada _single-genre_. Secara substansial, hubungan ini bersifat asosiatif dua arah (_bidirectional_): paparan lintas-genre memperluas audiens, dan lagu yang sudah sangat populer cenderung dikurasi ulang oleh kurator berbagai playlist genre.

### 6.2 AQ2 — Audio Features vs Popularity Across Genres

Analisis diperluas dari 5 fitur inti menjadi **9 fitur audio** pada `32.246` entri (dengan `n = 32.245` global dan `n = 4.865` rock khusus fitur `tempo` karena 1 `tempo = 0` disetel `NaN`). Ringkasan korelasi **Spearman $\rho$** dari [`reports/eda_summary_aq2_correlations.csv`](eda_summary_aq2_correlations.csv):

| Fitur Audio        | Global ($n=32.246$) |      EDM ($5.806$) |    Latin ($5.045$) |      Pop ($5.507$) |      R&B ($5.279$) |      Rap ($5.743$) | Rock ($4.866$) |
| ------------------ | ------------------: | -----------------: | -----------------: | -----------------: | -----------------: | -----------------: | -------------: |
| `danceability`     |         `+0.064***` |           `+0.003` |        `+0.064***` |        `+0.102***` |           `-0.004` | **`+0.169\***`\*\* |    `+0.059***` |
| `energy`           |         `-0.110***` |        `-0.116***` |        `-0.079***` |        `-0.063***` |        `-0.084***` |        `-0.114***` |    `-0.059***` |
| `valence`          |         `+0.037***` | **`+0.115\***`\*\* |           `+0.009` |          `+0.033*` | **`-0.136\***`\*\* |           `-0.025` |       `+0.011` |
| `acousticness`     |         `+0.123***` | **`+0.226\***`\*\* |        `+0.119***` |        `+0.071***` |        `+0.066***` |        `+0.078***` |       `+0.010` |
| `duration_min`     |         `-0.116***` | **`-0.213\***`\*\* |          `-0.036*` |        `-0.111***` | **`-0.202\***`\*\* |        `-0.114***` |       `-0.001` |
| `loudness`         |         `+0.069***` |          `+0.031*` | **`+0.229\***`\*\* |        `+0.142***` |        `+0.142***` |           `-0.003` |       `+0.007` |
| `instrumentalness` |         `-0.190***` | **`-0.272\***`\*\* |        `-0.188***` | **`-0.247\***`\*\* |        `-0.146***` |           `-0.007` |    `-0.078***` |
| `speechiness`      |            `+0.007` |         `-0.036**` |        `+0.073***` |        `+0.104***` |           `+0.010` |        `-0.060***` |      `-0.032*` |
| `tempo`            |          `-0.017**` |        `-0.122***` |           `-0.021` |        `-0.047***` |         `+0.043**` |        `+0.057***` |       `-0.012` |

_(Signifikansi: `_ p < 0.05`, `** p < 0.01`, `\*** p < 0.001`.)\*

![AQ2 — Heatmap Korelasi Spearman Fitur Audio vs Popularitas Lintas Genre](../figures/e2_aq2_audio_popularity_by_genre.png)

**Interpretasi AQ2:** Hubungan fitur audio dengan popularitas **tidak seragam** lintas genre—analisis agregat global menyamarkan heterogenitas dan bahkan **pembalikan arah korelasi**:

- **Pembalikan Tanda (_Sign Reversal_):** `valence` berkorelasi positif signifikan di `edm` ($\rho = +0.115$) namun berbalik negatif signifikan di `r&b` ($\rho = -0.136$, pendengar R&B cenderung menyukai nuansa emosional/melankolis). Hal serupa terjadi pada `tempo` (`edm` $\rho = -0.122$ vs `rap` $\rho = +0.057$) dan `speechiness` (`pop` $\rho = +0.104$ vs `rap` $\rho = -0.060$).
- **Kekuatan Spesifik Genre:** `loudness` paling kuat di `latin` ($\rho = +0.229$), `danceability` paling dominan di `rap` ($\rho = +0.169$) tetapi nol di `edm` ($\rho = +0.003$) dan `r&b` ($\rho = -0.004$), sementara `instrumentalness` berkorelasi negatif kuat pada `edm` ($\rho = -0.272$) dan `pop` ($\rho = -0.247$)—menandakan trek bervokal jauh lebih populer daripada instrumental murni.
- **Magnitudo Kecil-Moderat:** Nilai $|\rho| \le 0.272$ menegaskan bahwa karakteristik audio semata tidak menentukan popularitas secara tunggal; faktor eksternal (paparan playlist, reputasi artis, promosi) berperan besar.

### 6.3 AQ3 — Temporal Audio Trends Across Decades

Agregasi lintas dekade pada `28.352` track unik ([`reports/eda_summary_aq3_decades.csv`](eda_summary_aq3_decades.csv)):

| Dekade    |  N Track | Durasi Median (mnt) | Durasi IQR | Loudness Median (dB) | Loudness IQR | Acousticness Median | Acousticness IQR |
| --------- | -------: | ------------------: | ---------: | -------------------: | -----------: | ------------------: | ---------------: |
| `1950s`\* |      `3` |              `2.44` |     `0.24` |              `-5.02` |       `3.28` |             `0.437` |          `0.179` |
| `1960s`   |    `132` |              `3.16` |     `1.56` |          **`-9.45`** |       `4.65` |         **`0.291`** |          `0.433` |
| `1970s`   |    `783` |              `4.04` |     `1.54` |              `-9.34` |       `4.40` |             `0.158` |          `0.349` |
| `1980s`   |  `1.090` |              `4.32` |     `1.10` |              `-9.25` |       `5.85` |             `0.075` |          `0.211` |
| `1990s`   |  `2.081` |          **`4.36`** |     `1.08` |              `-8.21` |       `4.00` |         **`0.062`** |          `0.180` |
| `2000s`   |  `3.807` |              `3.99` |     `1.08` |              `-6.24` |       `3.21` |             `0.071` |          `0.234` |
| `2010s`   | `19.830` |              `3.46` |     `0.94` |          **`-5.88`** |       `3.23` |             `0.080` |          `0.248` |
| `2020s`   |    `626` |          **`3.15`** |     `0.84` |              `-6.41` |       `3.44` |         **`0.120`** |          `0.316` |

_(\*Catatan: `1950s` hanya memiliki $n=3$ lagu sehingga dikecualikan dari kurva tren kontinu agar tidak menimbulkan distorsi visual.)_

![AQ3 — Tren Durasi, Loudness, dan Acousticness Lintas Dekade (1963–2020)](../figures/e3_aq3_temporal_audio_trends.png)

**Interpretasi AQ3:**

1. **Eskalasi _Loudness War_ (`1960s → 2010s`):** Median `loudness` meningkat **`+3.57 dB`** dari `-9.45 dB` (`1960s`) ke puncak `-5.88 dB` (`2010s`) seiring kompresi rentang dinamis era CD dan musik digital, lalu sedikit melandai ke `-6.41 dB` pada `2020s` yang selaras dengan kebijakan normalisasi volume platform streaming.
2. **Pemendekan Durasi Era Streaming (`1990s → 2020s`):** Median durasi lagu memuncak pada era CD `1990s` (`4.36` menit), kemudian menyusut secara konsisten sebesar **`-1.21` menit** menjadi `3.15` menit pada `2020s` (dengan IQR mengecil dari `1.56` ke `0.84` menit), mencerminkan adaptasi industri terhadap metrik _replay_ dan _skip-rate_ streaming.
3. **Kurva `acousticness`:** Menurun tajam dari era rekaman organik `1960s` (`0.291`) menuju titik terendah pada `1990s` (`0.062`) saat dominasi synthesizer, rock elektrik, dan produksi elektronik, lalu menunjukkan _rebound_ moderat pada `2010s–2020s` (`0.080 → 0.120`) seiring tren produksi _lo-fi_, _indie-pop_, dan akustik modern.

### 6.4 Dampak Keputusan Preprocessing terhadap Hasil Analitis

Visualisasi berikut merangkum bukti langsung bagaimana dua keputusan wrangling kritis di Task C melindungi validitas temuan AQ1 dan AQ3:

![Dampak Keputusan Preprocessing terhadap Hasil EDA (AQ1 & AQ3)](../figures/e4_preprocessing_impact_eda.png)

1. **Deduplikasi Track-Level pada AQ1:** Tanpa deduplikasi ke level track unik, rata-rata popularitas lagu _cross-genre_ terinflasi dari `62.36` menjadi `65.51` (bias `+3.15` poin pada mean cross-genre dan `+2.36` poin pada selisih antar-kelompok) akibat lagu populer terhitung ganda di berbagai playlist.
2. **Multi-Granularity Date Parsing pada AQ3:** Memaksa format tanggal ketat `YYYY-MM-DD` akan menghapus `23.8%–33.3%` lagu era `1950s–1980s` (dibanding `0.99%` di `2010s`), yang berpotensi menimbulkan _survivorship / recency bias_ parah pada analisis tren historis.

---

## 7. Limitations, Potential Preprocessing Bias & Recommendations

1. **Bias _Playlist Scraping_ (Bukan Sampel Acak Global):** Dataset dikumpulkan dari `471` playlist pilihan pada `6` genre utama sehingga tidak mewakili seluruh katalog global Spotify (genre seperti jazz, classical, metal, atau musik daerah tidak terwakili).
2. **Artefak `track_popularity == 0`:** Sebanyak `9.73%` lagu _single-genre_ memiliki skor `track_popularity = 0` (kemungkinan akibat _re-upload_ album, pembaruan lisensi wilayah, atau lagu katalog lama yang jarang diputar pada waktu _scraping_). Hal ini diantisipasi menggunakan median, IQR, dan uji non-parametrik, namun tetap memengaruhi statistik berbasis rata-rata.
3. **Potensi Bias `keep_first` pada `primary_genre`:** Saat membentuk tabel track unik (`df_tracks`), kolom `primary_genre` ditetapkan dari kemunculan pertama lagu. Meski seluruh daftar genre asli tetap diawetkan pada kolom agregat (`track_exposure_summary`), analisis yang memakai `primary_genre` tunggal sensitif terhadap urutan baris sumber.
4. **Batas Snapshot Awal Tahun `2020`:** Data berakhir pada awal tahun `2020` (`n = 626` untuk `2020s`) dan sangat terpusat pada `2010s` (`69.9%` dari seluruh lagu unik), sehingga tren pasca-2020 (mis. era TikTok 2021–2026) belum tercakup.
5. **Penanganan `1` Nilai `tempo = 0`:** Dibiarkan `NaN` (tidak diimputasi) untuk menghindari penyuntikan angka sintetis pada lagu 4 detik; dampaknya dapat diabaikan (`0.003%`), dan ukuran sampel spesifik `tempo` dicatat transparan di AQ2.

**Rekomendasi Lanjutan:**

- Mengakuisisi snapshot terbaru melalui Spotify Web API agar tren `2020s` penuh dapat dievaluasi secara setara.
- Menggunakan skema pembobotan multi-genre (_fractional genre weighting_) sebagai alternatif `primary_genre` untuk analisis klasifikasi atau segmentasi lanjutan.

---

## 8. Documentation, Public Publication & Submission Checklist (Task F)

### 8.1 Ringkasan Artefak Publik

- **F1 — Public GitHub Repository:** [github.com/efanmenuliskode/final-project-data-wrangling-016-032](https://github.com/efanmenuliskode/final-project-data-wrangling-016-032) memuat seluruh data mentah & terproses, 5 Jupyter notebooks ([`01`](../notebooks/01_data_understanding.ipynb)–[`05`](../notebooks/05_kaggle_publication.ipynb)), 6 modul Python di [`src/`](../src/), 13 laporan CSV di [`reports/`](.), 10 visualisasi di [`figures/`](../figures/), [`requirements.txt`](../requirements.txt), [`README.md`](../README.md), dan laporan akhir ini.
- **F2 — Published Kaggle Notebook:** [`notebooks/05_kaggle_publication.ipynb`](../notebooks/05_kaggle_publication.ipynb) (`74` sel tereksekusi utuh) menyajikan narasi lengkap 7 bagian wajib (Introduction → Dataset → Quality Assessment → Cleaning & Transformation → Validation → EDA → Findings, Limitations & Conclusions) dan tertaut langsung ke GitHub Repository.
- **Final Presentation Deck:** [`presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf`](../presentation/FP_TSDW_Spotify_Wrangling_016_032_GoogleFonts.pdf) (`14` slide: 12 slide inti untuk presentasi 10 menit + 2 slide _backup_ teknis untuk sesi Q&A 5 menit).

### 8.2 Checklist Pemenuhan Rubrik (Seksi 11 `Final_Project_Instructions.md`)

- [x] Kelompok terdiri dari tepat 2 mahasiswa (`5052251016` & `5052251032`).
- [x] Dataset dipilih dari repositori resmi proyek (`Spotify Genre Dataset`).
- [x] Dataset asli (`spotify_songs.csv`) dipertahankan utuh (`VAL-10 PASS`).
- [x] Kamus data lengkap (`reports/data_dictionary.csv`).
- [x] Audit kualitas data (`6+` dimensi) dan `reports/quality_issue_log.csv` tersedia.
- [x] Perbandingan strategi missing-data alternatif & eksperimen terkontrol (`C1`) tersedia.
- [x] Minimal 4 transformasi bermakna terimplementasi (`6` operasi pada `C3`).
- [x] Integrasi data tervalidasi dari 2 tabel turunan terdemonstrasikan (`C4`).
- [x] Sensitivity analysis (`C5`) lengkap untuk AQ1, AQ2, dan AQ3.
- [x] Minimal 5 validasi otomatis terimplementasi (`10/10 PASS`, `VAL-01`–`VAL-10`).
- [x] Perbandingan kualitas data _before-and-after_ (`8` indikator + grafik) tersedia.
- [x] Minimal 4 visualisasi & 2 tabel ringkasan tersedia (`10` grafik & `13` tabel CSV).
- [x] Ketiga pertanyaan analitis (AQ1–AQ3) terjawab berbasis bukti statistik.
- [x] Pipeline berjalan secara _reproducible_ berbasis _relative path_ (`python src/pipeline.py`).
- [x] Repositori GitHub publik lengkap dan terdokumentasi (`README.md` + `final_report.md`).
- [x] Kaggle Notebook (`05_kaggle_publication.ipynb`) siap & tertaut ke GitHub.
- [x] Kontribusi kedua anggota terdokumentasi di laporan, README, dan riwayat commit GitHub.
- [x] Slide presentasi final (`14` slide PDF) telah selesai dan diaudit secara visual.

---

## 9. Conclusion

Proyek ini menunjukkan bahwa **_data wrangling_ yang disiplin, berbasis bukti, dan tervalidasi otomatis** merupakan prasyarat utama bagi analisis data yang tepercaya. Melalui pembedaan tegas antara _error sejati_ dan _observasi ekstrem valid_, perbandingan empiris metode imputasi (`MICE` vs median), parsing tanggal multi-granularitas, integrasi tabel turunan `m:1`, serta pengujian sensitivitas C5, pipeline ini berhasil meningkatkan seluruh indikator kualitas inti ke `100%` dan meluluskan `10/10` validasi otomatis (`VAL-01`–`VAL-10`) secara _reproducible_.

Pada sisi analitis, data bersih mengungkap tiga temuan konsisten: (1) paparan _cross-genre_ berasosiasi kuat dengan lonjakan popularitas lagu hingga median `87.0` pada `4+` genre; (2) hubungan fitur audio dengan popularitas sangat bergantung pada konteks genre bahkan mengalami pembalikan arah antar-genre; dan (3) lanskap audio musik populer berevolusi nyata mengikuti _loudness war_ (`1960s–2010s`) serta pemendekan durasi era _streaming_ (`1990s–2020s`).

---

## 10. Member Contributions, Academic Integrity, AI Disclosure & References

### 10.1 Pernyataan Kontribusi Anggota

| Anggota                         | NRP          | Kontribusi Substantif (Week 13–16)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| ------------------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Evan Rakadani Tsaqif**        | `5052251016` | **Task A** (Data Gathering, Profiling, Data Dictionary, Perumusan AQ1–AQ3, Workflow Diagram A6 pada [`01_data_understanding.ipynb`](../notebooks/01_data_understanding.ipynb)); **Task B** (Quality Audit 6+ dimensi, Outlier Detection, Initial `quality_issue_log.csv`, 4 Indikator Kualitas Awal & grafik B6 pada [`02_quality_assessment.ipynb`](../notebooks/02_quality_assessment.ipynb)); **Task E** (EDA AQ1–AQ3, uji non-parametrik Mann-Whitney/Kruskal-Wallis, korelasi Spearman/Pearson lintas genre, analisis dekade, visualisasi E1–E4, interpretasi & limitasi pada Bagian 2 [`04_validation_eda.ipynb`](../notebooks/04_validation_eda.ipynb)); serta **Shared Task F** (kompilasi Kaggle notebook, laporan akhir, & presentasi).              |
| **Zefanya Zachary Soelistiono** | `5052251032` | **Task C** (Perbandingan Missing-Data & Eksperimen 10% MCAR/MAR MICE, Cleaning & Standardization C2, 6 Transformasi & Z-Score C3, Integrasi 2 Tabel Turunan C4, dan Sensitivity Analysis C5 pada [`03_cleaning_transformation.ipynb`](../notebooks/03_cleaning_transformation.ipynb)); **Task D** (Automated Validation Suite `VAL-01`–`VAL-10`, Before-vs-After Quality Comparison 8 indikator & grafik D, serta Reproducible CLI Pipeline pada [`src/validation.py`](../src/validation.py), [`src/pipeline.py`](../src/pipeline.py), dan Bagian 1 [`04_validation_eda.ipynb`](../notebooks/04_validation_eda.ipynb)); modularisasi kode di [`src/`](../src/); serta **Shared Task F** (dokumentasi repositori, laporan akhir, & pembuatan slide presentasi). |

### 10.2 Integritas Akademik & _AI Usage Disclosure_

Sesuai Seksi 10 [`Final_Project_Instructions.md`](../Final_Project_Instructions.md):

- Seluruh angka statistik, hasil validasi (`10/10 PASS`), temuan masalah kualitas, dan visualisasi dihasilkan langsung dari eksekusi pipeline Python pada dataset asli tanpa fabrikasi.
- Kedua anggota memahami, meninjau, dan dapat menjelaskan seluruh alur metodologi serta implementasi kode yang dikumpulkan.
- **Disclosure Penggunaan AI:** Alat bantu berbasis AI (_LLM coding & documentation assistants_) digunakan secara terbatas sebagai pendamping dalam proses _refactoring_ struktur kode modular, peninjauan kualitas dokumentasi/laporan Markdown, serta mempertimbangkan beberapa pilihan alternatif untuk pembersihan data. Seluruh keputusan metodologis, verifikasi kode, eksekusi eksperimen, serta validasi angka akhir diverifikasi langsung oleh kedua anggota kelompok.

### 10.3 Referensi

1. Institut Teknologi Sepuluh Nopember — Departemen Sains Data. _Final Project Dataset Repository: Spotify Genre Dataset_. https://github.com/neni1705/FinalProject_DataWrangling-DS-ITS/tree/488de37a5a559275194d62baa48812ce69d2307c/Dataset
2. McKinney, W. et al. _pandas_, _NumPy_, _SciPy_, _scikit-learn_, _Matplotlib_, dan _Seaborn_ — dokumentasi resmi pustaka analitik Python (versi tercatat di [`requirements.txt`](../requirements.txt)).
