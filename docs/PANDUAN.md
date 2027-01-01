# Panduan: pasang, bikin preset, pakai

Dokumen ini pendamping [README](../README.md). README menjelaskan kenapa; di sini caranya. Isi preset dan cara agent memakainya: [ISI-PRESET](ISI-PRESET.md). Semua skill dibuat untuk tulisan berbahasa Indonesia. Kalau agent lo yang baca, arahkan ke berkas ini dan ke `skills/preset-suara/README.md`.

Daftar isi: [Yang dibutuhkan](#yang-dibutuhkan) · [Pasang](#pasang) · [Istilah](#istilah) · [Bikin preset](#bikin-preset-kalibrasi) · [Tinjau dan uji](#tinjau-dan-uji-uji) · [Pakai](#pakai) · [Periksa draf](#periksa-draf-audit) · [Potret dan kritik](#potret-dan-kritik-baca-kritis) · [Gabung dengan skill lain](#gabung-dengan-skill-lain) · [Pertanyaan umum](#pertanyaan-umum)

## Yang dibutuhkan

- Python 3.10 atau baru. Tanpa pip, tanpa dependensi.
- Agent yang membaca `~/.agents/skills` atau `~/.claude/skills`: Claude Code, Codex, pi, Antigravity, OpenCode. Semua skill di repo ini memakai format Agent Skills (berkas `SKILL.md`).
- Koneksi internet hanya untuk langkah mengumpulkan korpus dari feed atau sitemap.

## Pasang

**Cara paling ringkas, tanpa clone (butuh Node):**

```bash
npx skills add ans-4175/menulis-skills
```

Dijalankan di folder proyek, ketiga skill tersalin ke `./.agents/skills/` (`preset-suara`, `tulis-inti`, `baca-kritis`). Untuk semua proyek sekaligus: `npx skills add -g ans-4175/menulis-skills` (tersalin ke `~/.agents/skills/`). Tambah `--copy` bila secara bawaan dibuat tautan dan kamu ingin salinan. Perintah `npx skills list` menampilkan yang terpasang.

**Dengan git (tautan simbolis; cocok kalau mau menyunting repo atau menyimpan preset di dalamnya):**

```bash
git clone https://github.com/ans-4175/menulis-skills ~/workspaces/menulis
cd ~/workspaces/menulis
./install.sh
```

`install.sh` membuat tautan simbolis `~/.agents/skills/preset-suara`, `tulis-inti`, dan `baca-kritis` ke folder di repo, juga `~/.claude/skills` untuk Claude Code. Perubahan di repo langsung terlihat agent. Opsi: `./install.sh --copy` menyalin, `./install.sh --uninstall` menghapus yang dibuat skrip ini. Skrip tidak pernah menimpa folder yang tidak dibuatnya, karena folder itu bisa berisi preset lo sendiri.

**Tanpa git dan tanpa Node:**

```bash
curl -fsSL https://raw.githubusercontent.com/ans-4175/menulis-skills/main/install.sh | bash
```

Ini mengunduh salinan, bukan tautan.

**Di mana preset disimpan.** Di dalam folder skill yang terpasang: `…/preset-suara/presets/suara-<nama>-era-<rentang>.md`. Folder itu diabaikan git, jadi aman dari `git pull`. Namun `npx skills update` atau `install.sh` yang dijalankan ulang bisa mengganti isi folder skill. Sebelum memperbarui, salin folder `presets/` ke tempat lain, atau simpan juga salinannya di folder korpus lo.

**Setelah pasang:** restart sesi agent, atau jalankan `/reload`. Cek:

```bash
ls -la ~/.agents/skills | grep -E "preset-suara|tulis-inti|baca-kritis"     # pasang global
ls -la .agents/skills  | grep -E "preset-suara|tulis-inti|baca-kritis"     # pasang per proyek
```

Lalu coba di agent: `/skill:tulis-inti periksa: "Di era digital yang serba cepat ini, penting untuk diketahui bahwa..."`. Kalau skill merespons, pemasangan selesai.

**Memperbarui:** `npx skills update` (atau `git pull` lalu `./install.sh` untuk pemasangan git). Ingat cadangkan `presets/` lebih dulu.

## Istilah

| Istilah | Arti |
|---|---|
| preset | satu berkas `suara-<nama>-era-<rentang>.md` yang menjelaskan cara seseorang menulis, diukur dari korpusnya |
| korpus | kumpulan tulisan asli orang itu, satu berkas per tulisan, dengan frontmatter |
| rentang | nilai minimum sampai maksimum metrik yang benar-benar muncul di korpus (bukan norma ideal) |
| penanda | kebiasaan tulisan yang disertai kalimat asli dari korpus dan jumlah dokumen; ditandai [K] [S] [era] [T] [X] |
| daftar "bukan suara ini" | pola yang tidak pernah muncul di korpus; kalau muncul di draf, itu sisipan model |
| `jenis` | `suara sendiri` (tulisan lo) atau `suara target` (suara orang lain yang lo pelajari) |
| era | rentang tahun preset. Style berubah; era baru berarti preset baru |
| mode | KALIBRASI, PAKAI, AUDIT, UJI |

## Bikin preset (KALIBRASI)

### Langkah 1. Kumpulkan korpus

Satu berkas per tulisan di luar repo, misalnya `~/preset-suara-corpus-<nama>/corpus/<sumber>/`. Skrip `collect_corpus.py` membuatnya dari empat sumber: feed, sitemap, folder, atau zip. Semua cara sama saja; pilih yang paling dekat dengan tempat tulisan lo tersimpan.

```bash
S=~/.agents/skills/preset-suara/scripts

# feed Blogger (JSON), RSS, atau Atom. Blogger sering hanya memberi ringkasan: tambahkan --full
python3 $S/collect_corpus.py --feed "https://lo.blogspot.com/feeds/posts/default?alt=json&max-results=500" \
  --out ~/preset-suara-corpus-lo/corpus/blogspot --author "Nama lo" --full

# sitemap Substack atau WordPress. --language id hanya menyimpan tulisan berbahasa Indonesia
python3 $S/collect_corpus.py --sitemap https://lo.substack.com/sitemap.xml \
  --out ~/preset-suara-corpus-lo/corpus/substack --author "Nama lo" --language id

# folder berisi .txt, .md, atau .html, satu berkas per tulisan; subfolder ikut dibaca
python3 $S/collect_corpus.py --folder ~/Downloads/tulisan-lama \
  --out ~/preset-suara-corpus-lo/corpus/tulisan --author "Nama lo"

# arsip zip berisi berkas seperti itu; diekstrak ke folder sementara
python3 $S/collect_corpus.py --zip ~/Downloads/tulisan-lama.zip \
  --out ~/preset-suara-corpus-lo/corpus/arsip --author "Nama lo"
```

Folder dan zip tidak perlu URL. Yang belum didukung: `.docx` dan `.pdf`. Ekspor dulu ke `.txt` atau `.md` (misalnya dengan pandoc atau "Save as" di aplikasi), lalu arahkan ke folder hasilnya. Nama berkas sebaiknya diawali tanggal `YYYY-MM-DD-judul.md` supaya tanggalnya terbaca; kalau tidak, isi `--published`.

Tanggal diambil dari feed, sitemap, JSON-LD halaman, atau nama berkas yang diawali `YYYY-MM-DD`. Kalau tidak ada, isi `--published`. Berkas yang sudah ada tidak ditimpa, kecuali `--overwrite`.

Hasilnya berkas Markdown dengan frontmatter:

```yaml
---
title: "Judul"
source: "https://..."
published: 2014-01-20
created: 2026-12-15
author:
  - "Nama lo"
ai_assisted: false
tier_note: "A (no AI; check date and origin before using as a band)"
words: 846
tags:
  - "corpus-voice"
---
```

Syarat korpus untuk preset **suara**:

- Tulisan tanpa AI, atau yang lo nyatakan ditulis tanpa AI. Tanggal wajib.
- Bukan kutipan, terjemahan, rekaman, atau rekapan orang lain. Bukan puisi, kalau lo akan menulis prosa.
- Minimal 10 dokumen, idealnya 15 sampai 30, total 10.000 kata ke atas.
- Tahun menulis, bukan tahun tayang. Arsip di web sering memuat ulang tulisan lama dengan tanggal baru. Cari tahun aslinya di catatan akhir atau isi tulisan. Tidak ketemu? Tulis "tidak diketahui" dan keluarkan dari rentang era, jangan ditebak.
- Penulis tunggal. Periksa tiap tulisan: satu situs bisa memuat penulis lain, dan satu buku bisa memuat bab yang ditulis berdua.
- Kalau mengambil dari situs orang lain, baca `robots.txt` sampai habis, termasuk bagian khusus bot AI, dan hormati hak cipta. Teksnya simpan di mesin lo, jangan ikut repo.
- Tulisan yang ditulis bersama AI lalu lo sunting boleh dipakai untuk preset **genre**, tidak untuk preset suara.

### Langkah 2. Pisahkan pengecualian

Baca daftar berkas. Pindahkan yang bukan tulisan lo (artikel orang yang disalin, puisi, tugas dengan register lain, rekaman) ke `corpus/<sumber>/_excluded/` dan tulis alasannya di `tier_note`. Skrip pengukur melewati folder itu.

### Langkah 3. Ukur

```bash
python3 $S/measure_corpus.py \
  --group "A-pra-AI=~/preset-suara-corpus-lo/corpus/blogspot" \
  --out ~/preset-suara-corpus-lo/calibrasi/hasil-metrik.csv \
  --profile-out ~/preset-suara-corpus-lo/calibrasi/profil.json
```

Simpan dua berkas itu. Keduanya dipakai lagi waktu memeriksa draf. Keluaran: CSV per berkas, lalu ringkasan min/median/maks per kelompok. Berkas di bawah 8 kalimat tidak ikut ringkasan. Bila korpus lo punya dua era, ukur sebagai dua kelompok (`LABEL=FOLDER:DARI:SAMPAI`) supaya pergeserannya kelihatan.

Profil berisi diksi, kata tugas, konjungsi per kategori, paragraf, sikap, dan ritme. Ukur juga minimal satu korpus pembanding (penulis lain, jenis tulisan serupa) dengan `--group` kedua: lo dapat kata khas dan kata yang dihindari, dan nanti bisa tahu draf lo paling dekat ke suara siapa. Penjelasan tiap ukuran dan teorinya: [TEORI-UKUR.md](TEORI-UKUR.md). PDF pembanding: `python3 ~/.agents/skills/preset-suara/scripts/profile_pdf.py profil.json profil.pdf`.

### Langkah 4. Tetapkan rentang

- Pakai dokumen yang ≥400 kata. Dokumen pendek melebar artifisial.
- Rentang = min sampai maks setelah outlier dibuang, atau p10 sampai p90 untuk korpus besar.
- Tulisan lo sendiri harus lulus. Kalau ambang bawaan `metrik.py` (korpus penulis lain, register akademik) menandai tulisan lo, rentang korpus lo yang dipakai.
- Catat arahnya: lebih pendek atau lebih panjang, lebih kencang atau lebih longgar daripada ambang bawaan.

### Langkah 5. Serahkan ke agent

```text
/skill:preset-suara kalibrasi korpus di ~/preset-suara-corpus-lo/corpus/blogspot, era 2014-2022, pemilik "Nama lo"
```

Agent membaca korpus, menghitung penanda kandidat (berapa dokumen memuatnya, frekuensi per 1.000 kata), menandai keyakinannya, dan menulis draf preset dari `skills/preset-suara/template/template-preset-suara.md` ke `skills/preset-suara/presets/suara-lo-era-2014-2022.md` dengan status `DRAFT`. Prosedur lengkap yang diikuti agent ada di `skills/preset-suara/README.md`.

Klaim soal urutan, misalnya "kalimat panjang selalu disusul kalimat pendek", harus dibandingkan dengan urutan acak: kocok urutan kalimatnya, hitung lagi. Kalau hasilnya sama saja, itu bukan ciri khas.

Aturan untuk agent: tidak ada penanda tanpa kalimat asli dari korpus dan jumlah dokumen. Kalau agent mengarang penanda, tolak.

### Langkah 6. Tinjau per penanda

Baca draf. Untuk tiap penanda: "ya, saya memang begitu" atau "nggak, saya tidak pernah begitu". Yang ditolak dihapus, bukan dilunakkan. Ini soal kebenaran, bukan selera.

## Tinjau dan uji (UJI)

Preset belum terbukti sebelum dipakai menulis.

1. **Brief.** Satu topik yang lo memang mau tulis, dengan audiens dan fakta yang boleh dipakai. Kunci faktanya supaya dua draf sebanding.
2. **Dua atau tiga draf dari brief yang sama.** Draf A tanpa preset. Draf B dengan preset, semua penanda yang cocok. Draf C (opsional) dengan preset tanpa penanda [era] dan [X], untuk tulisan era sekarang. Cara kedua, lebih bersih untuk suara target: tulis draf A lebih dulu, lalu tulis ulang isinya dengan preset. Isi sama, suara berbeda.
3. **Peta penanda.** Agent menandai penanda mana yang melahirkan tiap kalimat di B dan C.
4. **Lo menandai per kalimat**, tanpa melihat peta dulu: ✓ kayak saya, ✗ bukan saya, ? boleh.
5. **Baca hasil.** Kalimat ✗ ditelusuri ke penandanya; penanda yang melahirkan ✗ dua kali diturunkan ([K] menjadi [T]) atau dihapus. Kalimat ✓ tanpa penanda yang jelas dicari contohnya di korpus; tidak ketemu berarti bukan penanda. Draf C lebih banyak ✓ daripada B berarti penanda era memang bukan target.
6. **Ulangi** dengan brief kedua bila perlu. Berhenti saat ✓ dominan dan tidak ada ✗ dari penanda yang sama dua kali.
7. **Simpan.** Draf yang lo setujui, setelah suntingan lo, disimpan ke korpus baru (`corpus/era-<tahun>/`). Itu korpus preset era berikutnya. Ubah `status` di frontmatter menjadi `aktif`.

Perintah ke agent: `/skill:preset-suara uji suara-lo-era-2014-2022 dengan brief: <topik, audiens, fakta>`.

Sesudah menandai, ukur tiap draf terhadap korpus suaranya (perintahnya di bagian Periksa draf). Angka menunjukkan penanda yang dipakai lebih sering daripada di korpus, dan suara mana yang paling dekat ke draf itu. Angka tidak menggantikan penilaian lo.

## Pakai

Skill ini tidak memanggil dirinya sendiri (`disable-model-invocation: true`). Lo memanggilnya kalau perlu. Contoh di dokumen ini memakai bentuk `/skill:nama` (pi). Di Claude Code tulis `/nama`, misalnya `/preset-suara pakai …`. Di agent lain, sebut nama skillnya di permintaan.

**Tulis dengan preset:**

```text
/skill:preset-suara pakai suara-lo-era-2014-2022 — LinkedIn post soal kenapa engineer perlu belajar bahasa bisnis. Fakta: ...
```

**Saat memakai skill menulis lain** (misalnya `linkedin-writing`), sebut preset di permintaan yang sama:

```text
/skill:linkedin-writing pakai preset suara-lo-era-2014-2022, topik ...
```

Skill yang lo sebut terakhir dimuat bersama skill pertama dalam satu putaran. Kalau skill menulis lo tidak mengenal preset, tambahkan sendiri satu baris di skill itu: "sebelum menulis, panggil preset-suara PAKAI dengan preset yang disebut pengguna".

**Tulis tanpa preset, aturan dasar saja:**

```text
/skill:tulis-inti tulis: artikel 600 kata tentang ...
/skill:tulis-inti sunting: <teks>
/skill:tulis-inti periksa: <teks>
```

MEMERIKSA memberi temuan berkode: `L` (larangan), `P` (pola tulisan model dan kepadatannya), `VP` (di luar rentang preset).

**Memakai suara target** (suara orang lain): sebut namanya, misalnya `suara-nama-penulis-era-2020-2023`. Skill tidak akan memilihnya sendiri. Hasilnya tulisan lo, bukan tulisan bernama pemilik suara.

**Urutan yang disarankan** untuk tulisan penting: `tulis-inti` (aturan dasar) → `preset-suara` PAKAI (suara) → draf → `preset-suara` AUDIT (suara terdekat, kebiasaan kata, ritme) → `tulis-inti` MEMERIKSA (kepadatan pola, daftar `pola-model`) → sunting tangan.

## Periksa draf (AUDIT)

```text
/skill:preset-suara audit ~/draf.md dengan suara-lo-era-2014-2022
```

Agent membaca blok `ukur` di preset, lalu membandingkan draf dengan tulisan aslinya. Lo juga bisa menjalankan skripnya sendiri (butuh CSV dan profil dari Langkah 3):

```bash
python3 ~/.agents/skills/preset-suara/scripts/compare_draft.py \
  --corpus-csv ~/preset-suara-corpus-lo/calibrasi/hasil-metrik.csv \
  --corpus-profile ~/preset-suara-corpus-lo/calibrasi/profil.json \
  --draft "Draf B=A-pra-AI:~/draf-b.md" --out ~/uji.json --pdf ~/uji.pdf --texts
```

`A-pra-AI` adalah nama kelompok yang lo pakai di Langkah 3. Baca hasilnya dengan urutan ini:

1. **Suara terdekat.** Dari semua korpus yang diukur, draf lo paling dekat ke siapa. Kalau bukan ke suara yang dituju, itu temuan pertama. Butuh minimal satu korpus pembanding.
2. **Profil, yaitu kebiasaan kata.** "Lebih tinggi" berarti penanda itu dipakai berlebihan. "Lebih rendah" berarti belum muncul.
3. **Band, yaitu ritme kalimat.** Draf di dalam atau di luar rentang tulisan korpus yang ≥400 kata.

Dua hal yang gampang keliru:

- **Lolos ritme belum berarti suaranya cocok.** Satu draf bisa masuk rentang ritme beberapa penulis sekaligus. Yang membedakan suara adalah jarak dan kebiasaan kata. Hasil ujinya ada di [TEORI-UKUR.md](TEORI-UKUR.md), bagian 9.
- **Tidak perlu semua baris "sesuai".** Tulisan asli pemiliknya sendiri juga tidak begitu. Betulkan yang mencolok, lalu berhenti. Sisanya penilaian lo.

Draf di bawah 8 kalimat dan puisi tidak bisa diukur dengan alat ini.

**Belum punya CSV dan profil?** Ada pemeriksaan cadangan, tapi hanya untuk ritme:

```bash
python3 ~/.agents/skills/preset-suara/scripts/metrik.py draf.md --preset semiformal
```

Baris `LULUS` atau `PERIKSA` di situ memakai ambang dari korpus penulis lain dengan register akademik. Yang menentukan tetap rentang di preset lo. Pilihan register: `semiformal` (blog, opini, LinkedIn), `akademik` (paper, laporan), `ajar` (bahan ajar).

## Potret dan kritik (baca-kritis)

Ini untuk orang yang menulis sendiri dan butuh pembaca, bukan penulis pengganti. Skill ini tidak pernah menulis larik, kalimat, judul, kerangka, atau penutup, walaupun diminta. Statusnya draf, untuk **puisi** dan **esai** (esai personal, opini, kolom, tulisan blog). Cerpen belum didukung.

**1. Siapkan kumpulannya.** Satu berkas dengan `# Judul` di awal tiap tulisan, atau satu tulisan per berkas `.md`/`.txt`. Simpan di luar repo publik. Kalau asalnya PDF, periksa lagi potongan larik dan jarak baitnya. Di bawah sepuluh tulisan, potretnya baru dugaan awal. Korpus yang lo kumpulkan dengan `collect_corpus.py` bisa langsung dipakai.

**2. Minta potret.**

```text
/skill:baca-kritis potret ~/puisi-saya/kumpulan.md
```

Lo dapat lima bagian: satu kalimat pengenal, ciri kuat yang layak dijaga, yang sudah penuh, yang masih kosong, dan tiga set pemantik. Agent menyimpan dua berkas di folder yang sama: `potret.md` dan `peta.csv`. Peta berisi hasil pembacaan per tulisan. Untuk puisi: siapa yang bicara, di mana, bagaimana ditutup. Untuk esai: apa pemicunya, apa buktinya, siapa lawannya, dan kesimpulan apa yang dicapai. Kalau ada yang salah baca, betulkan petanya. Koreksi lo yang menang.

**3. Minta pemantik lagi kalau perlu.**

```text
/skill:baca-kritis kasih pemantik, jangan soal tempat
```

Tiap set mengisi satu bagian yang kosong. Untuk puisi: tiga kata dan satu situasi, dan katanya dicek supaya belum pernah lo pakai. Untuk esai: satu pertanyaan dan bahan yang harus lo cari sendiri. "Kosong" bukan berarti kurang. Kalau satu arah memang sengaja lo hindari, bilang saja.

**4. Tulis, lalu minta dibaca.**

```text
/skill:baca-kritis baca puisi ini: <teks>
/skill:baca-kritis baca esai ini: <teks>
/skill:baca-kritis ini revisinya: <teks lama dan baru>
```

Jawabannya: yang bekerja, paling banyak tiga kelemahan, pertanyaan, lalu apa yang tulisan ini tambahkan atau ulangi dibanding potret lo.

**Menghitung sendiri, tanpa agent:**

```bash
C=~/.agents/skills/baca-kritis/scripts/cek_kumpulan.py
python3 $C ~/puisi-saya/kumpulan.md                         # kata, frasa, pembuka, penutup yang berulang
python3 $C ~/puisi-saya/kumpulan.md --kata obeng,balsam     # sudah pernah dipakai?
python3 $C ~/puisi-saya/kumpulan.md --puisi "judul"         # satu puisi terhadap sisanya
python3 $C ~/esai-saya --jenis esai                         # prosa: dihitung per kalimat
```

**Batasnya.** Tidak ada skor, karena bukti tentang AI sebagai juri karya kreatif masih bertentangan. Anggap hasilnya sebagai satu pembaca. Dasar dan batasnya ada di `skills/baca-kritis/references/SUMBER.md`.

## Gabung dengan skill lain

- **Skill menulis yang sudah lo punya** tidak perlu diubah. Sebut `preset-suara` di permintaan, atau tambahkan satu baris pemanggil di skill itu.
- **Pemeriksaan kepadatan pola** sudah ada di dalam `tulis-inti` (mode MEMERIKSA, daftar `skills/tulis-inti/references/pola-model.md`: 30 pola tulisan model, dihitung kepadatannya). Skill pemeriksa tambahan milikmu boleh dipakai sesudahnya; bukan syarat. Preset menangani rentang dan penanda; daftar pola menangani yang berulang. Pola yang terbukti di korpus lo bukan temuan.
- **Skill "humanizer" lama** (misalnya `human-noise-injection`) sebaiknya diganti: tekniknya dipetakan ke preset atau ke aturan dasar. Contoh pemetaan ada di `skills/preset-suara/references/peta-human-noise-injection.md`.
- **Skill lo sendiri mau dipanggil otomatis?** Hapus `disable-model-invocation: true` dari frontmatter `SKILL.md`. Konsekuensinya, skill masuk ke konteks setiap sesi.

## Pertanyaan umum

**Kenapa draf saya ditandai "terlalu rendah" oleh metrik bawaan, padahal itu memang gaya saya?**
Ambang bawaan dikalibrasi dari korpus penulis lain. Rentang di preset lo yang menang. Itu sebabnya preset ada.

**Boleh memakai tulisan yang saya tulis bersama AI?**
Untuk preset genre (struktur medium), boleh. Untuk preset suara, tidak: yang terukur adalah ritme model, bukan ritme lo.

**Berapa korpus minimal?**
10 dokumen dan 10.000 kata untuk mulai. 15 sampai 30 dokumen untuk rentang yang stabil.

**Bahasa lain bisa?**
Ketiga skill ini dibuat untuk bahasa Indonesia. Daftar kata di alat ukurnya (konjungsi, kata tugas, partikel) dan semua aturan `tulis-inti` berbahasa Indonesia. Untuk bahasa lain, hasil ukurnya tidak bisa dipegang.

**Kenapa tidak ada skor detektor AI?**
Karena bukan tujuan. Mengejar skor membuat prosa lebih buruk (lihat `references/SUMBER.md`). Preset diukur dengan rentang dan dinilai lo.

**Bagaimana membagikan repo tanpa membagikan preset?**
Sudah begitu. `skills/preset-suara/presets/suara-*.md` ada di `.gitignore`. Yang ikut repo hanya mesinnya.

**Preset lama masih perlu disimpan?**
Ya, sebagai contoh era. Ubah `status` menjadi `usang`. Skill tidak memilihnya otomatis.

**Agent tidak menemukan skillnya?**
Cek tautan simbolis ada, restart sesi atau `/reload`, lalu panggil dengan `/skill:nama-skill`. Nama skill harus sama dengan nama folder.

## Rujukan

- Prosedur lengkap untuk agent: `skills/preset-suara/README.md`
- Aturan dasar menulis: `skills/tulis-inti/SKILL.md` dan `references/` di dalamnya
- Sumber riset dengan penanda mutu: `skills/*/references/SUMBER.md`
- Apa yang diukur, teorinya, dan batasnya: [TEORI-UKUR.md](TEORI-UKUR.md)
