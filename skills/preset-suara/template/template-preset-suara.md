---
type: preset-suara
jenis: "suara sendiri | suara target (suara orang lain yang ingin dipelajari pemakai)"
siapa: "[NAMA]"
era: "[TAHUN sampai TAHUN, misalnya 2018-2024]"
status: "DRAFT untuk tinjauan [NAMA]; belum dipakai skill mana pun"
berlaku_untuk: "[jenis tulisan, misalnya: esai, opini, tulisan panjang]"
tidak_berlaku_untuk: "[jenis tulisan yang butuh preset lain]"
dibuat: YYYY-MM-DD
kedaluwarsa: "buat preset baru begitu ada minimal 3 tulisan era berikutnya yang dinyatakan tanpa AI"
korpus: "corpus/[folder]"
ukur:
  csv: "[path lengkap]/calibrasi/hasil-metrik.csv"
  profil: "[path lengkap]/calibrasi/profil.json"
  kelompok: "[LABEL yang dipakai di measure_corpus.py]"
---

# Preset Suara: [NAMA], era [rentang]

Satu paragraf: dari apa preset ini dibuat, dan untuk siapa. Tulis juga kalimat ini: style bisa berubah. Kalau tulisan sekarang berbeda, buat preset era baru; jangan paksa tulisan baru masuk preset lama.

Tingkat keyakinan: **[K]** tiga dokumen bebas atau lebih; **[S]** stabil sepanjang era; **[K-era]** khas era ini, belum diketahui apakah bertahan; **[T]** satu dokumen; **[X]** khas era awal dan sudah hilang, jangan dipakai.

## 0. Korpus dan kepercayaan

| Tingkat | Dokumen | Tahun | Alasan |
|---|---|---|---|
| A. Patokan | [judul] | [tahun] | penulis tunggal, tanpa AI, prosa |
| B. Pendukung | [judul] | [tahun] | [misalnya register lain] |
| D. Dikecualikan | [judul] | [tahun] | [misalnya kutipan orang lain, puisi, tugas] |

## 1. Rentang angka

Salin dari `calibrasi/hasil-metrik.csv` untuk dokumen tingkat A yang ≥400 kata. Rentang = nilai minimum sampai maksimum yang benar-benar muncul, tanpa outlier. Tulisan [NAMA] sendiri harus lulus.

| Metrik | Min | Median | Maks |
|---|---|---|---|
| Rerata panjang kalimat | | | |
| Simpangan baku panjang kalimat | | | |
| Kalimat ≤10 kata (persen) | | | |
| Kalimat ≥28 kata (persen) | | | |
| Koordinasi pada kalimat panjang | | | |
| Konektor antarkalimat per 100 kata | | | |
| Verba ringan per 100 kata | | | |
| merupakan per 1.000 kata | | | |
| Enumerasi "seperti" per 1.000 kata | | | |
| Kepadatan pemadat per 1.000 kata | | | |
| Em dash dan en dash di prosa | | | |

Cacah: adalah [n] berbanding merupakan [n]. Triplet [n] per 1.000 kata. Kalimat pendek lepas [n] per 1.000 kata. Penyangkalan antisipatif [n]. `dimana` [n].

Satu kalimat tentang arah rentang dibanding ambang bawaan `metrik.py`, dan aturan mana di inti yang ditimpa rentang ini.

## 2. Penanda suara

Satu subbagian per kebiasaan, dengan kalimat asli dari korpus dan jumlah dokumen yang memuatnya.

### 2.1 [Nama kebiasaan] **[K/S/T]**

[Uraian satu sampai tiga kalimat. Sebut berapa dari N dokumen yang memuatnya.]

> [Kalimat asli dari dokumen tingkat A. (Judul dokumen)]

### 2.2 [Nama kebiasaan] **[K/S/T]**

[Uraian dan contoh.]

## 3. Bukan suara ini

Pola yang tidak pernah muncul di korpus. Kalau muncul di draft, itu sisipan model atau gaya lain.

| Absen dari korpus | Tindakan |
|---|---|
| [pola] | [penggantinya] |

Sebutkan juga larangan inti yang ditimpa preset ini, dan untuk jenis tulisan apa penimpaannya berlaku.

## 4. Contoh penerapan

Ilustrasi rekaan, bukan kutipan.

**Sebelum:**

> [Paragraf gaya model generik, 60 sampai 90 kata.]

**Sesudah:**

> [Paragraf yang sama dalam suara [NAMA] untuk register yang dituju.]

Tulis satu baris: penanda mana yang dipakai, dan mana yang sengaja tidak dipakai karena sudah [X] atau karena register.

## 5. Yang masih kurang

| Kebutuhan | Status |
|---|---|
| [Register atau era yang belum terwakili] | [kosong atau sebagian] |

## 6. Cara pakai

1. Sebut nama preset. Tanpa nama, jangan menebak.
2. Muat aturan inti lebih dulu, lalu preset ini.
3. Tulis. Ukur draf dengan `scripts/compare_draft.py` memakai `ukur` di frontmatter. Baca suara terdekat, lalu kebiasaan kata, lalu ritme (bagian 1).
4. Kebiasaan yang berlebihan dikurangi, yang hilang ditambah bila isinya memang menuntut. Lalu berhenti. Sisanya penilaian manusia.
