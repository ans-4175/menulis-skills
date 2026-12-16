# menulis-skills

> *README ini ditulis memakai salah satu preset di repo ini: suara target Agus Mulyadi, era 2018–2022. Anggap saja demo.*

Suatu sore saya minta tolong sebuah robot. "Tolong tulis dengan suara saya," kata saya. Robot itu mengangguk, kalau ia punya kepala, lalu dalam tiga detik mengeluarkan satu paragraf. "Di era digital yang serba cepat ini…" Asuuuuuu.

Padahal saya yakin, seumur hidup saya belum pernah menulis kalimat "serba cepat". Sekali pun tidak. Maklum, saya orangnya santai.

Repo ini berisi dua skill untuk agent (Claude Code, Codex, pi, Antigravity, OpenCode) yang menulis bahasa Indonesia. Satu bikin mesin berhenti menulis seperti siaran pers yang sekolah bisnis. Satu lagi bikin mesin menulis seperti orang tertentu. Orang tertentu itu bisa kamu.

## Dua skill

- **`tulis-inti`**. Aturan dasar menulis Indonesia. Sepuluh larangan, sebelas kewajiban, dan uji kalimat yang tidak kelihatan skrip mana pun. Sifatnya seperti guru bahasa yang galak tapi sayang: "quick win" dibuang, "seperti yang kita ketahui" dibuang, "semoga bermanfaat" dibuang. Yang tinggal, kalimat.
- **`preset-suara`**. Mengukur cara seseorang benar-benar menulis dari korpus tulisannya sendiri, lalu mengubahnya menjadi satu berkas. Sifatnya seperti tukang jahit yang mau bikin baju persis badan. Dia tidak bertanya "kira-kira mau model apa?" Dia megang badan, mengukur, mencatat. Hasilnya bukan "santai tapi tajam". Hasilnya: rata-rata kalimat 11 kata, separuh kalimat pendek-pendek, konektor antarkalimat nol, "tapi" 3,7 per 1.000 kata dan "namun" 0,2.

Angka di paragraf tadi bukan karangan. Itu hasil kalibrasi pertama kami dari 24 esai tahun 2012–2015 milik pemilik repo. Setelah presetnya dipakai menulis, katanya draf tanpa preset "kaku", draf dengan preset "lebih enak, style tulisan aku kerasa". Saya ikut senang. Walau bukan saya yang menulis.

Style berubah. Preset 2013 bukan preset 2026. Karena itu setiap preset punya **era**, dan penanda era lama dicatat, bukan dipaksakan. Wong yang dulu pakai "bray", sekarang tidak.

## Dua jenis preset

| `jenis` | Arti | Dipilih otomatis? |
|---|---|---|
| `suara sendiri` | dari tulisan kamu sendiri, era tertentu | ya, bila era dan register cocok |
| `suara target` | suara penulis yang kamu pelajari (mentor, penulis favorit) | tidak. Hanya kalau disebut namanya |

Suara target dipakai untuk tulisan milikmu. Bukan untuk menerbitkan atas nama pemilik suara. Jangan. Nanti dua-duanya jadi malu.

## Pasang

```bash
git clone https://github.com/ans-4175/menulis-skills ~/workspaces/menulis
cd ~/workspaces/menulis && ./install.sh
```

Tanpa git: `curl -fsSL https://raw.githubusercontent.com/ans-4175/menulis-skills/main/install.sh | bash`. Cukup Python 3, tanpa dependensi. Restart sesi setelah pasang. Kedua skill hanya bicara kalau dipanggil (`disable-model-invocation: true`), lewat `/skill:preset-suara …` atau `/skill:tulis-inti …`. Sama seperti tukang jahit yang baik: tidak masuk ke kamar kamu sebelum dipanggil.

## Tiga menit, dari tulisan lama ke preset

```bash
# 1. kumpulkan korpus: feed Blogger/RSS/Atom, sitemap Substack, atau folder .txt/.md/.html
python3 ~/.agents/skills/preset-suara/scripts/kumpul_korpus.py \
  --feed "https://kamu.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
  --out ~/preset-suara-corpus-kamu/corpus/blogspot --author "Nama kamu" --full

# 2. ukur. Rentang = yang benar-benar muncul di tulisan kamu, bukan norma ideal
python3 ~/.agents/skills/preset-suara/scripts/ukur_korpus.py \
  --kelompok "A-pra-AI=~/preset-suara-corpus-kamu/corpus/blogspot" \
  --out ~/preset-suara-corpus-kamu/calibrasi/hasil-metrik.csv

# 3. serahkan sisanya ke agent
/skill:preset-suara kalibrasi korpus di ~/preset-suara-corpus-kamu/corpus/blogspot, era 2014-2022, pemilik "Nama kamu"
```

Agent membaca korpus, menandai penanda dengan kalimat asli dan jumlah dokumen, lalu menulis draf preset dari template. Kamu menyetujui atau menolak tiap penanda. Bukan dengan perasaan. Dengan "ya, saya memang begitu" atau "nggak, saya tidak pernah begitu".

Lalu **UJI**: dua draf dari brief yang sama, dengan dan tanpa preset. Kamu tandai per kalimat. ✓ kayak saya. ✗ bukan saya. ? boleh. Penanda yang melahirkan ✗ dua kali diturunkan atau dihapus. Tanpa peradilan. Draf yang kamu setujui jadi korpus era berikutnya.

Syarat korpus: tulisan tanpa AI (atau yang kamu nyatakan begitu), bertanggal, prosa, bukan kutipan atau rekaman orang lain. Tulisan yang ditulis bersama AI boleh untuk preset **genre**, tidak untuk preset **suara**. Bayangkan mengukur badan kamu lewat baju orang lain.

## Pakai

```text
/skill:preset-suara pakai suara-kamu-era-2018-2024 <brief>
/skill:preset-suara audit draf.md
/skill:tulis-inti <tulis, sunting, atau periksa>
```

Aturan yang tidak boleh dilanggar: fakta, angka, dan kutipan tidak diubah demi suara; tidak ada salah ketik palsu; bentuk kalimat apa pun yang muncul tiga kali adalah pola; masuk rentang, berhenti. Skor detektor AI bukan tujuan. Detektor itu seperti satpam mal: tersenyum ke yang membawa tas belanja, mengusir yang cuma mau ke toilet.

## Isi repo

```
skills/
  tulis-inti/                    aturan dasar: 10 larangan, 11 kewajiban, uji kalke dan personifikasi,
                                 positif palsu, register yang tidak disunting, kaidah EYD/KBBI
  preset-suara/
    SKILL.md                     mode KALIBRASI, PAKAI, AUDIT, UJI
    README.md                    prosedur lengkap untuk agent dan manusia
    presets/                     suara-<nama>-era-<rentang>.md; milik masing-masing, diabaikan git
    template/template-preset-suara.md
    scripts/kumpul_korpus.py     feed, sitemap, atau folder → berkas korpus dengan frontmatter
    scripts/ukur_korpus.py       folder korpus → CSV dan rentang min/median/maks
    scripts/metrik.py            satu draf menurut register (MIT, dari humanizer-indonesia)
    references/                  peta human-noise-injection, sumber riset
```

Preset tidak ikut repo. `presets/suara-*.md` ada di `.gitignore`. Mesin publik, suara tinggal di mesin masing-masing. Ibarang salon: gunting dan cermin boleh dilihat orang, potongan rambut kamu tidak perlu.

## Aturan main

- **Terukur, bukan dideskripsikan.** Penanda butuh kalimat asli dari korpus dan jumlah dokumen. Tidak ada kalimat, tidak ada penanda.
- **Tulisan pemiliknya sendiri harus lulus.** Ambang bawaan `metrik.py` (korpus PRIB, register akademik) menandai tulisan pemilik repo ini sendiri. Rentang korpus yang menang.
- **Masuk rentang, berhenti.** Setelah itu mengejar metrik atau skor detektor membuat prosa lebih buruk. Pemilik menilai sisanya.
- **Suara bukan genre.** Siapa menulis, medium mana. Jangan campur korpusnya.
- **Fakta tidak menekuk demi suara.** Kalau angkanya 13 persen, jangan jadi "belasan persen" demi irama.

## Kredit

Cara kalibrasi mengikuti [humanizer-indonesia](https://github.com/adhiprib/humanizer-indonesia): preset suara dari korpus pra-AI, metrik dikalibrasi ke penulisnya, "metrik syarat perlu, bukan cukup". `scripts/metrik.py` kode MIT dari sana, lisensi disertakan. Aturan inti diadaptasi dari [bahasa-skills](https://github.com/alvinindra/bahasa-skills) (MIT) dan [bahasa-indonesia-plain](https://gist.github.com/orepras/3e1ca8974fc51d11825f142fa6a66635). Dasar risetnya: Kobak dkk. 2025 (Science Advances), Paech dkk. 2025 (Antislop), Reinhart dkk. 2025, Clark dkk. 2026, Graphite "AI Tells" 2026, ISO 24495-1:2023, Ivan Lanin, EYD V, KBBI. Daftar lengkap dengan penanda mutu ada di `skills/*/references/SUMBER.md`. README ini ditulis memakai preset suara target Agus Mulyadi sebagai demo. Tidak ada satu kalimat pun di sini yang diambil dari tulisan beliau, dan repo ini tidak berafiliasi dengannya. Gaya tidak bisa dicuri. Kalimat bisa, dan kami tidak melakukannya.

## Lisensi

MIT. Bikin preset kamu sendiri sebelum bikin preset orang lain. Kalau belum, ya sudah. Baca ulang README ini pelan-pelan.
