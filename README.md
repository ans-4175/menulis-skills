# menulis-skills

> *README ini ditulis dengan salah satu preset contoh: suara target Agus Mulyadi, era 2018–2022. Anggap saja demo. Kalimatnya milik repo ini, bukan milik beliau.*

## Singkatnya

Tiga skill **bahasa Indonesia** untuk agent. `tulis-inti` membuang gaya robot. `preset-suara` membuat agent menulis dengan suara seseorang, diukur dari tulisan aslinya. `baca-kritis` kebalikannya: kamu yang menulis, agent yang membaca dan mengkritik.

![Alur preset-suara: pasang, bikin preset dari tulisan sendiri, nilai drafnya, lalu pakai untuk menulis](docs/alur.svg)

| Langkah | Yang kamu lakukan | Yang kamu ketik |
|---|---|---|
| **1. Pasang** | jalankan di terminal, lalu restart sesi agent | `npx skills add -g ans-4175/menulis-skills` |
| **2. Bikin** | kumpulkan minimal 10 tulisanmu yang tanpa AI, total 10.000 kata, dalam satu folder | `/skill:preset-suara kalibrasi korpus di ~/tulisan-saya, era 2018-2024, pemilik "Nama kamu"` |
| **3. Nilai** | baca draf ujinya, tandai tiap kalimat: ✓ kayak saya, ✗ bukan, ? boleh | `/skill:preset-suara uji suara-kamu-era-2018-2024 dengan brief: <topik, pembaca, fakta>` |
| **4. Pakai** | kasih topik dan faktanya | `/skill:preset-suara pakai suara-kamu-era-2018-2024: <topik, pembaca, fakta>` |
| **5. Periksa** | ukur draf terhadap presetnya | `/skill:preset-suara audit draf.md dengan suara-kamu-era-2018-2024` |

**Kenapa perlu preset?** Tanpa petunjuk, agent menulis dengan gaya rata-rata yang bisa ditulis siapa saja. Bilang "santai tapi tajam" tidak menolong, karena tidak ada yang bisa diperiksa. Preset adalah satu berkas berisi rentang angka, kebiasaan yang dibuktikan kalimat asli, dan daftar yang tidak pernah kamu tulis. Agent membacanya sebelum menulis, lalu mengukur drafnya. Contoh dan cara kerjanya: [Isi preset](docs/ISI-PRESET.md).

Belum punya preset? `tulis-inti` langsung bisa dipakai: `/skill:tulis-inti sunting: <teks>`.

Menulis puisi atau esai sendiri dan takut mengulang-ulang? `/skill:baca-kritis potret ~/tulisan-saya`.

Di Claude Code, `/skill:preset-suara` ditulis `/preset-suara`. Langkah lengkapnya ada di [Panduan](docs/PANDUAN.md).

**Buat agent:** baca `skills/preset-suara/SKILL.md` untuk memilih mode, lalu `skills/preset-suara/README.md` untuk langkah KALIBRASI dan UJI. Jangan mengarang penanda, jangan mengubah fakta, dan jangan menebak preset. Preset baru berstatus `DRAFT` sampai pemiliknya menilai.

## Ceritanya

Sore itu saya minta tolong sebuah robot. Saya kasih satu topik, robot itu menjawab dalam tiga detik, dan kalimat pertamanya: "Di era digital yang serba cepat ini, penting bagi kita untuk memahami…". Saya baca dua kali, pelan-pelan, dan saya tidak menemukan satu kata pun yang hanya bisa ditulis tentang topik itu. Maklum, mungkin paragraf itu sudah jadi sebelum saya selesai mengetik.

"Dih, kok kayak siaran pers, Mas," kata istri saya dari dapur. Dia memang kebetulan lewat, tapi katanya benar.

Paragraf itu bukan salah robot, tapi salah petunjuk saya. Paragraf itu kalimat yang bisa ditulis siapa saja tentang apa saja. Yang menyebalkan, saya sendiri sudah mulai menulis begitu tiap kali saya minta bantuan robot tanpa petunjuk yang jelas. Hadeeeh.

Maka saya kumpulkan tiga skill bahasa Indonesia untuk agent (Claude Code, Codex, pi, Antigravity, OpenCode). Satu tugasnya mengusir siaran pers yang sekolah bisnis dari keyboard kamu. Satu lagi bikin mesin menulis seperti orang tertentu. Orang tertentu itu bisa kamu. Yang ketiga datang belakangan, untuk orang yang tidak mau dituliskan sama sekali.

## Tiga skill di dalamnya

- **`tulis-inti`**: aturan dasar menulis Indonesia. Sepuluh larangan, sebelas kewajiban, uji kalimat yang tidak memihak skrip mana pun, dan satu daftar tiga puluh ciri tulisan robot yang dihitung kepadatannya. Sifatnya seperti guru bahasa yang galak tapi sayang. "Quick win" dibuang, "seperti yang kita ketahui" dibuang, "semoga bermanfaat" dibuang. Yang tinggal kalimat.
- **`preset-suara`**: mengukur cara seseorang benar-benar menulis dari korpus tulisannya sendiri, lalu mengubahnya menjadi satu berkas. Sifatnya seperti tukang jahit yang mau bikin baju persis badan. Dia tidak bertanya "kira-kira mau model apa?" Dia megang badan, mengukur, mencatat. Hasilnya bukan "santai tapi tajam". Hasilnya angka: rata-rata kalimat 11,5 kata, hampir separuh kalimat 10 kata ke bawah, "tapi" 7,3 per 1.000 kata dan "tetapi" 2,0.
- **`baca-kritis`** (draf, untuk puisi dan esai): membaca tulisanmu tanpa pernah menuliskan satu kalimat pun. Sifatnya seperti teman yang jujur di warung kopi. Dia menunjuk baris mana yang bekerja, baris mana yang lemah, lalu bertanya. Pulpennya tetap di tangan kamu.

## Potret karakter tulisanmu

Preset dan potret sama-sama lahir dari menghitung dan mengutip. Arahnya yang berlawanan.

| | Preset (`preset-suara`) | Potret (`baca-kritis`) |
|---|---|---|
| Pembacanya | agent | kamu |
| Gunanya | menulis dengan gaya itu | sadar gaya sendiri, lalu memilih kapan keluar |
| Kebiasaan yang sering muncul | diikuti | dipertanyakan |

Urutannya: **potret** (ciri khasmu, dengan bukti) → **peta** (mana yang sudah penuh, mana yang masih kosong) → **pemantik** (untuk puisi: tiga kata dan satu situasi; untuk esai: satu pertanyaan dan bahan yang harus kamu cari sendiri) → kamu menulis → **kritik** (tulisan baru ini menambah warna, atau mengulang yang lama). "Kosong" bukan berarti kurang. Itu arah, dan kamu yang memilih.

```text
/skill:baca-kritis potret ~/puisi-saya
/skill:baca-kritis kasih pemantik buat tulisan berikutnya
/skill:baca-kritis baca esai ini: <teks>
```

Baru satu penulis esai yang menilai potretnya, dan ia mengenali dirinya di situ. Penilaian per bagian belum ada, dan cerpen belum didukung. Caranya ada di [Panduan, bagian Potret dan kritik](docs/PANDUAN.md#potret-dan-kritik-baca-kritis).

## Dua jenis preset

| `jenis` | Arti | Dipilih otomatis? |
|---|---|---|
| `suara sendiri` | dari tulisan kamu sendiri, era tertentu | ya, bila era dan register cocok |
| `suara target` | suara penulis yang kamu pelajari (mentor, penulis favorit) | tidak. Hanya kalau disebut namanya |

Suara target dipakai untuk tulisan milikmu. Bukan untuk menerbitkan atas nama pemilik suara. Jangan, nanti dua-duanya jadi malu.

## Pasang

```bash
npx skills add ans-4175/menulis-skills
```

Satu perintah, tanpa clone. Perintah ini butuh Node; skrip di dalamnya butuh Python 3, tanpa pip, tanpa dependensi. Restart sesi agent setelah pasang.

Ketiga skill hanya bicara kalau dipanggil (`disable-model-invocation: true`). Sama seperti tukang jahit yang baik: dia tidak masuk ke kamar kamu sebelum dipanggil. Untuk semua proyek sekaligus (`npx skills add -g ans-4175/menulis-skills`), lewat git, atau tanpa Node sama sekali: [Panduan, bagian Pasang](docs/PANDUAN.md#pasang).

## Pakai

```text
/skill:preset-suara pakai suara-kamu-era-2018-2024 <brief>
/skill:preset-suara audit draf.md
/skill:tulis-inti <tulis, sunting, atau periksa>
```

Skill tidak menebak suara. Kalau kamu tidak menyebut preset, atau preset yang ada tidak cocok dengan era dan register, ia menulis dengan suara netral dan bilang begitu. Urutan untuk tulisan yang penting, cara memakai preset bersama skill menulis lain, dan cara membaca hasil AUDIT: [Panduan, bagian Pakai](docs/PANDUAN.md#pakai).

## Bikin preset dari tulisan lama

```bash
S=~/.agents/skills/preset-suara/scripts   # atau ./.agents/skills/preset-suara/scripts bila dipasang per proyek

# 1. kumpulkan korpus: feed Blogger/RSS/Atom, sitemap Substack, folder .txt/.md/.html, atau zip
python3 $S/collect_corpus.py --feed "https://kamu.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
  --out ~/preset-suara-corpus-kamu/corpus/blogspot --author "Nama kamu" --full

# 2. ukur. Rentang = yang benar-benar muncul di tulisan kamu, bukan norma ideal.
#    --profile-out menambah diksi, kata tugas, sambung, paragraf, sikap, ritme
python3 $S/measure_corpus.py \
  --group "A-pra-AI=~/preset-suara-corpus-kamu/corpus/blogspot" \
  --out ~/preset-suara-corpus-kamu/calibrasi/hasil-metrik.csv \
  --profile-out ~/preset-suara-corpus-kamu/calibrasi/profil.json

# 3. serahkan sisanya ke agent
/skill:preset-suara kalibrasi korpus di ~/preset-suara-corpus-kamu/corpus/blogspot, era 2014-2022, pemilik "Nama kamu"
```

Agent membaca korpus, menandai penanda dengan kalimat asli dan jumlah dokumen, lalu menulis draf preset. Kamu menyetujui atau menolak tiap penanda. Bukan dengan perasaan. Dengan "ya, saya memang begitu" atau "nggak, saya tidak pernah begitu". Lalu **UJI**: draf dengan dan tanpa preset, dari brief yang sama, kamu tandai per kalimat. Syarat korpus dan langkah 4 sampai 8: [Panduan, bagian Bikin preset](docs/PANDUAN.md#bikin-preset-kalibrasi).

## Mau ngapain? Ke mana

| Mau | Buka |
|---|---|
| Tahu isi preset dan cara agent memakainya | [Isi preset](docs/ISI-PRESET.md) |
| Pasang, lalu coba lima menit | [Panduan: Pasang](docs/PANDUAN.md#pasang) |
| Menulis dengan preset, atau memeriksa draf | [Panduan: Pakai](docs/PANDUAN.md#pakai), [Periksa draf](docs/PANDUAN.md#periksa-draf-audit) |
| Bikin preset dari tulisan lama | [Panduan: Bikin preset](docs/PANDUAN.md#bikin-preset-kalibrasi); prosedur untuk agent: `skills/preset-suara/README.md` |
| Mengenali karakter puisi atau esai sendiri, minta pemantik, atau minta kritik | [Panduan: Potret dan kritik](docs/PANDUAN.md#potret-dan-kritik-baca-kritis) |
| Menguji preset dengan draf | [Panduan: Tinjau dan uji](docs/PANDUAN.md#tinjau-dan-uji-uji) |
| Tahu apa yang diukur, teorinya, dan batasnya | [TEORI-UKUR.md](docs/TEORI-UKUR.md) |
| Sumber riset dan penanda mutunya | `skills/*/references/SUMBER.md` |

## Isi repo

```
docs/alur.svg                   gambar alur di README
docs/ISI-PRESET.md              kenapa perlu preset, apa isinya, dan cara agent memakainya
docs/PANDUAN.md                 pasang, bikin preset, pakai, periksa draf
docs/TEORI-UKUR.md              apa yang diukur, teorinya, dan batasnya
skills/
  tulis-inti/                    aturan dasar: 10 larangan, 11 kewajiban, uji kalimat dan personifikasi,
                                 30 pola tulisan model, positif palsu, register yang tidak disunting, kaidah EYD dan KBBI
  baca-kritis/                   draf, untuk puisi dan esai: mode POTRET, PEMANTIK, BACA, BANDING; tidak pernah menulis untukmu
    references/puisi.md          urutan membaca puisi, uji klise dan penutup, cara mengisi peta
    references/esai.md           peristiwa dan perkara, uji argumen, sisi peta, pemantik untuk esai
    scripts/cek_kumpulan.py      mencacah yang berulang di satu kumpulan, mengecek kata, mencacah peta
  preset-suara/
    SKILL.md                     mode KALIBRASI, PAKAI, AUDIT, UJI
    README.md                    prosedur lengkap untuk agent dan manusia
    presets/                     suara-<nama>-era-<rentang>.md; milik masing-masing, diabaikan git
    template/template-preset-suara.md
    scripts/collect_corpus.py    feed, sitemap, folder, atau zip → berkas korpus dengan frontmatter
    scripts/measure_corpus.py    folder korpus → CSV, rentang, dan profil diksi, sambung, paragraf, sikap, ritme
    scripts/compare_draft.py     draf terhadap korpus: band, profil, dan jarak ke tiap korpus
    scripts/profile_pdf.py       profil JSON → PDF pembanding antar-kelompok
    scripts/metrik.py            satu draf menurut register (MIT, dari humanizer-indonesia; nama asli dipertahankan)
    references/                  peta human-noise-injection, sumber riset
```

Preset tidak ikut repo. `presets/suara-*.md` ada di `.gitignore`. Mesinnya publik, suaranya tinggal di mesin masing-masing. Ibarat salon: gunting dan cermin boleh dilihat orang, potongan rambut kamu tidak perlu.

## Aturan main

- **Terukur, bukan dideskripsikan.** Penanda butuh kalimat asli dari korpus dan jumlah dokumen. Tidak ada kalimat, tidak ada penanda.
- **Tulisan kamu sendiri harus lulus.** Ambang bawaan `metrik.py` dikalibrasi dari korpus penulis lain dengan register akademik. Kalau ia menandai gaya kamu yang memang gaya kamu, rentang korpus kamu yang menang.
- **Masuk rentang, berhenti.** Setelah itu mengejar metrik atau skor detektor membuat prosa lebih buruk. Detektor itu seperti satpam mal: tersenyum ke yang membawa tas belanja, mengusir yang cuma mau ke toilet.
- **Suara bukan genre.** Siapa menulis, medium mana. Jangan campur korpusnya.
- **Fakta tidak menekuk demi suara.** Kalau angkanya 13 persen, jangan jadi "belasan persen" demi irama.

## Kredit dan atribusi

- **Cara kalibrasi dan `scripts/metrik.py`**: [humanizer-indonesia](https://github.com/adhiprib/humanizer-indonesia) karya Pribadi Mumpuni Adhi (adhiprib), MIT. `metrik.py` disalin dari versi 1.4; teks lisensinya ada di `skills/preset-suara/scripts/LICENSE-humanizer-indonesia.txt`. Skill itu sendiri dikembangkan dari [humanizer](https://github.com/blader/humanizer) karya blader (MIT).
- **Aturan inti `tulis-inti`**: diadaptasi dari [bahasa-skills](https://github.com/alvinindra/bahasa-skills) karya Alvin Indra (alvinindra), MIT, dan dari gist [bahasa-indonesia-plain](https://gist.github.com/orepras/3e1ca8974fc51d11825f142fa6a66635) karya orepras. Teks lisensi upstream ada di `skills/tulis-inti/LICENSE-upstream.txt`.
- **Teori pengukuran**: Halliday dan Hasan 1976 (kohesi), Mosteller dan Wallace 1964 serta Burrows 2002 (kata tugas sebagai sidik jari), Dunning 1993 (kata khas), Hyland 2005 dan Biber 2006 (sikap), Prince 1981 dan Hoey 2005 (struktur informasi). Penjelasannya di [TEORI-UKUR.md](docs/TEORI-UKUR.md).
- **Riset tentang teks model**: Kobak dkk. 2025 (Science Advances), Paech dkk. 2025 (Antislop), Reinhart dkk. 2025, Clark dkk. 2026, Graphite "AI Tells" 2026. Rujukan kaidah: ISO 24495-1:2023, Ivan Lanin, EYD V, KBBI. Daftar lengkap dengan penanda mutu: `skills/*/references/SUMBER.md`.
- **Cara membaca `baca-kritis`**: I.A. Richards 1929, Rachmat Djoko Pradopo, Michael Riffaterre 1978, Viktor Shklovsky 1917, dan Critical Response Process dari Liz Lerman. Untuk esai: Vivian Gornick, Phillip Lopate, dan Stephen Toulmin. Mana yang dibaca langsung dan mana yang lewat ringkasan ditandai di `skills/baca-kritis/references/SUMBER.md`.
- **Contoh suara di README ini**: preset suara target Agus Mulyadi, era 2018–2022, dibuat dari korpus tulisan beliau yang tidak ikut repo. Tidak ada satu kalimat pun di sini yang diambil dari tulisan beliau, dan repo ini tidak berafiliasi dengannya.
- **Contoh di [Isi preset](docs/ISI-PRESET.md)**: preset suara target Pidi Baiq, era 2013, dari tulisan di blog beliau yang tidak ikut repo. Satu kutipan pendek dicantumkan dengan judul tulisannya. Draf contohnya ditulis agent, dan repo ini tidak berafiliasi dengan beliau.

## Lisensi

MIT. Bikin preset kamu sendiri sebelum bikin preset orang lain. Kalau belum, ya sudah. Baca ulang README ini pelan-pelan.
