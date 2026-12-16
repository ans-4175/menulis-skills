# Sumber

Penanda mutu: **[P]** primer atau praktisi (dokumen resmi, tulisan pelaku langsung, repo asli); **[S]** sekunder (blog agensi, media); **[A]** akademik (jurnal, pracetak, korpus terbuka).

## Mekanisme preset dan metrik

- humanizer-indonesia v1.7.2, adhiprib (PRIB) **[P]**. https://github.com/adhiprib/humanizer-indonesia. `SKILL.md` (alur 8 langkah, 17 pengukuran GPTZero), `references/suara-prib-id.md` (preset suara dari korpus 2008 sampai 2025; tier A sampai D; penanda [K] [S] [T] [X]; aturan "tulisan penulis sendiri harus lulus"), `references/suara-template-id.md`, `scripts/metrik.py` v1.4 (MIT). Dasar langsung rentang, penanda bertingkat, daftar "bukan suara ini", dan "metrik syarat perlu bukan cukup".
- bahasa-skills v1.4.0, alvinindra **[P]**. https://github.com/alvinindra/bahasa-skills. `bahasa-inti` (10 Larangan Keras, "jangan menukar slop dengan slop", "yang bukan slop"), `sumber/` dengan penanda mutu dan catatan keandalan, `penelitian/laporan.md` (eksperimen terdaftar, hasil tidak signifikan, dilaporkan jujur). Dasar aturan inti dan mode menyunting.
- Gist bahasa-indonesia-plain, orepras **[P]**. https://gist.github.com/orepras/3e1ca8974fc51d11825f142fa6a66635. Plain language, trauma-informed, literasi angka, RASA.

## Bukti tentang teks model

- Kobak dkk. 2025, Science Advances **[A]**. https://www.science.org/doi/10.1126/sciadv.adt3813. 15 juta abstrak PubMed; kata gaya melonjak (delves 28×); sekurangnya 13,5 persen abstrak 2024 diproses LLM; tell yang publik menurun setelah diketahui.
- Paech dkk. 2025, Antislop, ICLR 2026 **[A]**. https://arxiv.org/abs/2510.15061. Sidik slop per model; pola lebih dari 1.000× manusia; membanned token merusak.
- Reinhart dkk. 2025 (PNAS) **[A]**, arXiv 2410.16107; Terčon dan Dobrovoljc 2025, survei 44 studi **[A]**; Clark, Martin dan Mahowald 2026 **[A]**, arXiv 2610.29162; Graphite "AI Tells" 2026 **[S]**, https://graphite.io/research/ai-tells; Shaib dkk. 2024 **[A]**; Holtzman dkk. 2020 **[A]**; UID (Jaeger dan Levy 2007; Meister dkk. 2020) **[A]**. Semua diringkas dengan penilaian kekuatan bukti di https://github.com/etodanik/deslop/blob/main/references/research.md. Dasar "dua profil slop" (bengkak dan terlalu mampat), "frekuensi bukan kepatutan", Goodhart, dan aturan "masuk rentang, berhenti".
- GPTZero, perplexity dan burstiness **[P]**. https://support.gptzero.me/articles/9585228410-how-do-i-interpret-burstiness-or-perplexity. Tidak dipakai sejak musim gugur 2023. Dasar "skor detektor bukan tujuan".

## Teori tulisan

- Halliday dan Hasan 1976, Cohesion in English **[A]**: lima alat kohesi. Biber 1988 **[A]**: involved vs informational. Prince 1981; Firbas 1959 **[A]**: given-new. Grice 1975 **[A]**: empat maxim.
- Ivan Lanin, "Bahasa Indonesia yang baik dan benar" (2010) **[P]**: benar vs baik, lima ragam. Gorys Keraf, Komposisi (1980) **[A]**: kalimat efektif.
- ISO 24495-1:2023 plain language **[P]**. SAMHSA 2014 trauma-informed **[P]**.
- Nielsen Norman Group, "The Four Dimensions of Tone of Voice" (2016) **[P]**.

## Riset pengiring

- Riset lengkap tiga skill dan teori, 15 Des 2026, dengan semua tautan: `~/obs-brain/wiki/synthesis/menulis-indonesia-prinsip-dan-arsitektur-skill.md` dan `~/obs-brain/raw/riset-menulis-indonesia-tiga-skill-teori-2026-12-15.md`.

## Catatan keandalan

1. Ambang bawaan `metrik.py` dikalibrasi dari korpus satu penulis (PRIB) register akademik. Untuk penulis lain, rentang harus diambil dari korpus penulis itu; ambang bawaan hanya pembanding.
2. Belum ada studi korpus kosakata berlebih untuk bahasa Indonesia. Daftar negative bersifat kualitatif sampai studi semacam itu ada.
3. Riset deslop dan Graphite memakai korpus Inggris. Arah temuan (register, ritme, substitusi) dipakai; angkanya tidak dipindahkan ke bahasa Indonesia.
