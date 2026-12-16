# Peta: ke mana tiap teknik human-noise-injection pergi

Skill `human-noise-injection` (tujuh teknik, dipilih 2 sampai 4 per teks, dipanggil sebelum polish dan slop-check) digantikan oleh preset suara. Alasannya: tekniknya campuran tiga hal yang berbeda, dan pemilihan dengan kuota melahirkan pola sendiri.

Sumber teknik menurut SKILL aslinya: 20+ artikel seorang penulis nawala, 10 artikel Blogspot Ans 2013 sampai 2015, dan Nathan Baugh lewat Vonnegut. Tiap teknik diperiksa terhadap korpus Ans (24 esai 2012 sampai 2015 + Engineer's Growth 2020).

| # | Teknik | Asal | Ke mana | Alasan |
|---|---|---|---|---|
| 1 | Self-deprecating open atau aside | penulis nawala, Ans | **Preset Ans 2.21** pembuka dengan sikap, bukan topik **[K]** | Tujuh dari 24 esai membuka dengan sikap: "Ooh lama tak berdiskusi", "Duh, sebenarnya ini novel lama", "Waduh, judulnya ini berat", "Sumpah, ini bukan tulisan porno" |
| 2 | Abrupt transition (seruan huruf kapital di tengah kalimat) | penulis nawala | **Dibuang untuk Ans** | Nol kemunculan di korpus Ans. Ini suara penulis sumber |
| 3 | Imperfect metaphor (perbandingan kasar dari bahasa sehari-hari) | penulis nawala | **Dibuang untuk Ans**; diganti preset 2.6 analogi keseharian | Ans memakai analogi, tetapi tidak yang kasar; tidak ada di korpus |
| 4 | Mid-writing self-awareness | Ans | **Preset Ans 2.8** komentar tentang tulisan sendiri **[K]** | "Duh, tulisan saya kok jadi kaku dan berat gini sekarang" (Anak Filsafat), "Eh, ini saya mau nulis apa sih" (Membagi Kebahagiaan) |
| 5 | No-resolution closing | penulis nawala, Ans | **Preset Ans 2.13** salam dan berhenti di observasi **[K-era]**; 2.18 penutup mengulang metafora **[2020]** | "Salam waras !" memang milik Ans (Skizofrenia Sosial). Sudah hilang pada 2020 |
| 6 | Organic code-switch | penulis nawala | **Preset Ans 2.22** interjeksi Inggris **[K-era]**; istilah teknis miring **[S]** | "Yes, sweet revenge dude", "Greeting, human !" di era blog; "Individual Contributor (IC)" pada 2020 |
| 7 | Dear friend frame | Baugh, Vonnegut | **Aturan umum, bukan suara**: tulis untuk satu orang nyata | Berlaku untuk semua penulis; masuk aturan inti, bukan preset |
| tambahan | Numbered-but-not-list | Ans | **Preset Ans 2.11** penanda urutan **[K]** | "Pertama, Kedua, Ketiga"; "Ini foya-foya pertama. Kedua," |
| tambahan | Philosophical overthinking | Ans | **Preset Ans 2.23** topik sehari-harian dibaca lewat filsafat **[K]** | Sibuk, warnet, ulang tahun, memaafkan, semuanya diperlakukan sebagai soal filsafat |

## Alur yang berubah

Sebelum:

```
DRAFT → human-noise-injection (2 sampai 4 teknik) → polish → ai-slop-checker → deliver
```

Sesudah:

```
BRIEF (fakta dikunci) → DRAFT dengan aturan inti + preset, tanpa kuota penanda
→ AUDIT (rentang preset + pola kepadatan di tulis-inti) → UJI atau tinjauan pemilik → deliver
```

Dua perubahan yang penting:
- Penanda dipakai saat isinya menuntut, bukan dipilih 2 sampai 4 dari daftar. Kuota melahirkan pola sendiri (lihat `references/SUMBER.md`, Graphite 2026 dan Goodhart).
- Penanda era ([K-era], [X]) bukan target untuk tulisan era berikutnya. Skill lama memakai korpus 2013 sampai 2015 untuk tulisan 2026 tanpa membedakan era.
