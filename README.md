# menulis-skills

> *README ini ditulis memakai salah satu contoh implementasi: suara target Agus Mulyadi, era 2018–2022. Anggap saja demo.*

Suatu sore saya minta tolong sebuah robot. "Tolong tulis dengan suara saya," kata saya. Robot itu mengangguk, kalau ia punya kepala, lalu dalam tiga detik mengeluarkan satu paragraf. "Di era digital yang serba cepat ini…" Asuuuuuu.

Padahal saya yakin, seumur hidup saya belum pernah menulis kalimat "serba cepat". Sekali pun tidak. Maklum, saya orangnya santai.

Repo ini berisi dua skill untuk agent (Claude Code, Codex, pi, Antigravity, OpenCode) yang menulis bahasa Indonesia. Cara pakai lengkapnya ada di [docs/PANDUAN.md](docs/PANDUAN.md); yang di bawah ini ringkasannya. Satu tugasnya mengusir siaran pers yang sekolah bisnis dari keyboard kamu. Satu lagi bikin mesin menulis seperti orang tertentu. Orang tertentu itu bisa kamu.

## Dua skill

- **`tulis-inti`**. Aturan dasar menulis Indonesia. Sepuluh larangan, sebelas kewajiban, dan uji kalimat yang tidak kelihatan skrip mana pun. Sifatnya seperti guru bahasa yang galak tapi sayang: "quick win" dibuang, "seperti yang kita ketahui" dibuang, "semoga bermanfaat" dibuang. Yang tinggal, kalimat.
- **`preset-suara`**. Mengukur cara seseorang benar-benar menulis dari korpus tulisannya sendiri, lalu mengubahnya menjadi satu berkas. Sifatnya seperti tukang jahit yang mau bikin baju persis badan. Dia tidak bertanya "kira-kira mau model apa?" Dia megang badan, mengukur, mencatat. Hasilnya bukan "santai tapi tajam". Hasilnya: rata-rata kalimat 11 kata, separuh kalimat pendek-pendek, konektor antarkalimat nol, "tapi" 3,7 per 1.000 kata dan "namun" 0,2.

## Dua jenis preset

| `jenis` | Arti | Dipilih otomatis? |
|---|---|---|
| `suara sendiri` | dari tulisan kamu sendiri, era tertentu | ya, bila era dan register cocok |
| `suara target` | suara penulis yang kamu pelajari (mentor, penulis favorit) | tidak. Hanya kalau disebut namanya |

Suara target dipakai untuk tulisan milikmu. Bukan untuk menerbitkan atas nama pemilik suara. Jangan. Nanti dua-duanya jadi malu.

## Pasang

```bash
npx skills add ans-4175/menulis-skills
```

Satu perintah, tanpa clone. Butuh Node; skripnya butuh Python 3, tanpa dependensi. Restart sesi setelah pasang. Kedua skill hanya bicara kalau dipanggil (`disable-model-invocation: true`), lewat `/skill:preset-suara …` atau `/skill:tulis-inti …`. Sama seperti tukang jahit yang baik: tidak masuk ke kamar kamu sebelum dipanggil.

Mau pasang untuk semua proyek sekaligus, atau dengan git (tautan simbolis, cocok kalau mau menyunting repo): `npx skills add -g ans-4175/menulis-skills`, atau lihat [Panduan, bagian Pasang](docs/PANDUAN.md#pasang).

## Tiga menit, dari tulisan lama ke preset

```bash
S=~/.agents/skills/preset-suara/scripts   # atau ./.agents/skills/preset-suara/scripts bila dipasang per proyek

# 1. kumpulkan korpus: feed Blogger/RSS/Atom, sitemap Substack, folder .txt/.md/.html, atau zip
python3 $S/collect_corpus.py --feed "https://kamu.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
  --out ~/preset-suara-corpus-kamu/corpus/blogspot --author "Nama kamu" --full
python3 $S/collect_corpus.py --zip ~/Downloads/tulisan-lama.zip --out ~/preset-suara-corpus-kamu/corpus/arsip --author "Nama kamu"

# 2. ukur. Rentang = yang benar-benar muncul di tulisan kamu, bukan norma ideal.
#    --profile-out menambah diksi, kata tugas, sambung, paragraf, sikap, ritme; dua kelompok ke atas = kata khas
python3 $S/measure_corpus.py \
  --group "A-pra-AI=~/preset-suara-corpus-kamu/corpus/blogspot" \
  --out ~/preset-suara-corpus-kamu/calibrasi/hasil-metrik.csv \
  --profile-out ~/preset-suara-corpus-kamu/calibrasi/profil.json

# 3. serahkan sisanya ke agent
/skill:preset-suara kalibrasi korpus di ~/preset-suara-corpus-kamu/corpus/blogspot, era 2014-2022, pemilik "Nama kamu"
```

Agent membaca korpus, menandai penanda dengan kalimat asli dan jumlah dokumen, lalu menulis draf preset dari template. Kamu menyetujui atau menolak tiap penanda. Bukan dengan perasaan. Dengan "ya, saya memang begitu" atau "nggak, saya tidak pernah begitu". Lalu **UJI**: dua draf dari brief yang sama, dengan dan tanpa preset, kamu tandai per kalimat. Langkah 4 sampai 8, syarat korpus, dan cara UJI: [Panduan](docs/PANDUAN.md#bikin-preset-kalibrasi).

## Pakai

```text
/skill:preset-suara pakai suara-kamu-era-2018-2024 <brief>
/skill:preset-suara audit draf.md
/skill:tulis-inti <tulis, sunting, atau periksa>
```

Aturan yang tidak boleh dilanggar: fakta, angka, dan kutipan tidak diubah demi suara; tidak ada salah ketik palsu; bentuk kalimat apa pun yang muncul tiga kali adalah pola; masuk rentang, berhenti. Skor detektor AI bukan tujuan. Detektor itu seperti satpam mal: tersenyum ke yang membawa tas belanja, mengusir yang cuma mau ke toilet.

Memakai preset bersama skill menulis lain, urutan yang disarangan, dan cara membaca hasil AUDIT: [Panduan, bagian Pakai](docs/PANDUAN.md#pakai).

## Isi repo

```
docs/PANDUAN.md                 pasang, bikin preset, pakai: panduan lengkap
docs/TEORI-UKUR.md              apa yang diukur, teorinya, dan batasnya
skills/
  tulis-inti/                    aturan dasar: 10 larangan, 11 kewajiban, uji kalke dan personifikasi,
                                 positif palsu, register yang tidak disunting, kaidah EYD/KBBI
  preset-suara/
    SKILL.md                     mode KALIBRASI, PAKAI, AUDIT, UJI
    README.md                    prosedur lengkap untuk agent dan manusia
    presets/                     suara-<nama>-era-<rentang>.md; milik masing-masing, diabaikan git
    template/template-preset-suara.md
    scripts/collect_corpus.py    feed, sitemap, folder, atau zip → berkas korpus dengan frontmatter
    scripts/measure_corpus.py    folder korpus → CSV, rentang, dan profil diksi/sambung/paragraf/sikap/ritme
    scripts/profile_pdf.py       profil JSON → PDF pembanding antar-kelompok
    scripts/metrik.py            satu draf menurut register (MIT, dari humanizer-indonesia; nama asli dipertahankan)
    references/                  peta human-noise-injection, sumber riset
```

Preset tidak ikut repo. `presets/suara-*.md` ada di `.gitignore`. Mesin publik, suara tinggal di mesin masing-masing. Ibarat salon: gunting dan cermin boleh dilihat orang, potongan rambut kamu tidak perlu.

## Aturan main

- **Terukur, bukan dideskripsikan.** Penanda butuh kalimat asli dari korpus dan jumlah dokumen. Tidak ada kalimat, tidak ada penanda.
- **Tulisan kamu sendiri harus lulus.** Ambang bawaan `metrik.py` dikalibrasi dari korpus penulis lain dengan register akademik; ia bisa menandai tulisan kamu yang memang gaya kamu. Rentang korpus kamu yang menang.
- **Masuk rentang, berhenti.** Setelah itu mengejar metrik atau skor detektor membuat prosa lebih buruk. Pemilik menilai sisanya.
- **Suara bukan genre.** Siapa menulis, medium mana. Jangan campur korpusnya.
- **Fakta tidak menekuk demi suara.** Kalau angkanya 13 persen, jangan jadi "belasan persen" demi irama.

## Kredit

Cara kalibrasi mengikuti [humanizer-indonesia](https://github.com/adhiprib/humanizer-indonesia): preset suara dari korpus pra-AI, metrik dikalibrasi ke penulisnya, "metrik syarat perlu, bukan cukup". `scripts/metrik.py` kode MIT dari sana, lisensi disertakan. Aturan inti diadaptasi dari [bahasa-skills](https://github.com/alvinindra/bahasa-skills) (MIT) dan [bahasa-indonesia-plain](https://gist.github.com/orepras/3e1ca8974fc51d11825f142fa6a66635). Dasar risetnya: Kobak dkk. 2025 (Science Advances), Paech dkk. 2025 (Antislop), Reinhart dkk. 2025, Clark dkk. 2026, Graphite "AI Tells" 2026, ISO 24495-1:2023, Ivan Lanin, EYD V, KBBI. Daftar lengkap dengan penanda mutu ada di `skills/*/references/SUMBER.md`. README ini ditulis memakai preset suara target Agus Mulyadi sebagai demo. Tidak ada satu kalimat pun di sini yang diambil dari tulisan beliau, dan repo ini tidak berafiliasi dengannya. Gaya tidak bisa dicuri. Kalimat bisa, dan kami tidak melakukannya.

## Lisensi

MIT. Bikin preset kamu sendiri sebelum bikin preset orang lain. Kalau belum, ya sudah. Baca ulang README ini pelan-pelan.
