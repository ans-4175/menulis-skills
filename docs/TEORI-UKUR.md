# Teori di balik pengukuran

Dokumen ini menjelaskan apa yang dihitung `scripts/measure_corpus.py` (bagian band dan bagian profil), mengapa fitur itu yang dipilih, dari teori mana, dan di mana batasnya. Untuk cara menjalankan, lihat [PANDUAN.md](PANDUAN.md). Untuk sumber dengan penanda mutu, lihat `skills/preset-suara/references/SUMBER.md`.

Contoh angka di dokumen ini diambil dari tiga korpus pra-AI bahasa Indonesia dari tiga penulis (esai, cerita, nawala) yang kami ukur dengan skrip ini. Pemiliknya disebut suara A, suara B, dan suara C.

Satu prinsip sebelum semuanya: **fitur yang baik untuk preset adalah fitur yang bisa lo tulis dengan sengaja.** Fitur yang tidak bisa dilatih (misalnya rasio kata yang hanya muncul sekali) berguna untuk mendeteksi siapa penulisnya, tetapi tidak berguna untuk menulis seperti dia. Karena itu tidak semua fitur stylometri masuk.

## 1. Dua lapis pengukuran

| Lapis | Dihitung oleh | Sifat |
|---|---|---|
| **Band** (rentang) | `metrik.py` dari humanizer-indonesia: panjang dan variasi kalimat, konektor wacana, verba ringan, merupakan, enumerasi, pemadat, tanda pisah, triplet, kalimat pendek lepas, penyangkalan antisipatif, diagnostik kaidah | angka per dokumen, diringkas min/median/maks per kelompok |
| **Profil** | bagian profil di `measure_corpus.py`: diksi, kata tugas, konjungsi per kategori, paragraf, sikap, ritme | angka per kelompok, ditulis ke JSON dengan `--profile-out` |

Band menjawab "seberapa panjang dan seberapa bervariasi kalimatnya". Profil menjawab "kata apa yang dipakai, bagaimana disambung, bagaimana paragrafnya dibangun, dan bagaimana sikapnya".

## 2. Ritme kalimat (band)

**Apa:** rerata panjang kalimat, simpangan baku, persen kalimat ≤10 kata, persen kalimat ≥28 kata.

**Teori:** variasi panjang kalimat adalah fitur stylometri tertua (Holmes 1998) dan salah satu yang paling stabil untuk membedakan teks manusia dari teks model. Graphite (2026), pada 9.984 topik dan sembilan model, menemukan simpangan baku panjang kalimat manusia 17,0 berbanding model 5,8 sampai 8,4 pada artikel web; tanda ini konsisten arahnya di semua keluarga model. Dasar teori informasinya: teks berprobabilitas tertinggi cenderung rata (Holtzman dkk. 2020); manusia menyebar informasi tidak merata (Uniform Information Density, Jaeger & Levy 2007).

**Batas:** angka bergantung genre. 17,0 untuk artikel web bahasa Inggris; untuk esai blog Indonesia pra-AI yang kami ukur, rerata 9 sampai 14 kata dan simpangan baku 3,7 sampai 8. Karena itu rentang diambil dari korpus pemilik, bukan dari norma.

## 3. Kohesi dan konjungsi (band dan profil)

**Apa (band):** 14 konektor antarkalimat per 100 kata (Selain itu, Namun demikian, Oleh karena itu, dan sejenisnya).

**Apa (profil):** semua konjungsi Indonesia yang terdaftar, dikelompokkan menurut taksonomi Halliday & Hasan (1976): aditif, adversatif, kausal, temporal; ditambah kondisional, tujuan, pengecualian, dan pelengkap (bahwa). Juga berapa banyak kalimat yang dibuka konjungsi.

**Teori:** Halliday & Hasan (1976) membedakan lima alat kohesi: reference, substitution, ellipsis, conjunction, lexical cohesion. Teks yang mengalir bisa bersambung tanpa konjungsi sama sekali, lewat pengulangan kata kunci dan klitik -nya (lexical cohesion dan reference). Survei Terčon & Dobrovoljc (2025, 44 studi) menemukan teks model justru lebih sedikit memakai however, but, because, if daripada manusia; Jadi yang membedakan bukan jumlah konjungsi, melainkan apakah konjungsinya menyebut hubungan nyata. Markey dkk. (2024) menyebut teks ChatGPT "dense and disconnected".

**Cara baca:** pada tiga korpus itu, adversatif tertinggi 12,9 per 1.000 kata (suara A, terutama "tapi"), temporal tertinggi 16,2 (suara B, "saat", "sampai"), dan adversatif terendah 4,9 bersama seruan tertinggi (suara C). Adversatif tinggi menandai tulisan yang banyak membalik klaim; temporal tinggi menandai narasi berurutan waktunya; adversatif rendah dengan seruan tinggi menandai sarkasme sekali sabet, bukan perdebatan.

**Batas:** daftar konjungsi adalah kandidat, bukan kamis lengkap. Tambahkan sesuai korpus.

## 4. Kata tugas sebagai sidik jari (profil)

**Apa:** sekitar 300 kata tugas Indonesia dalam sembilan kategori (kata ganti, preposisi, negasi dan kuantifier, aux dan modal, partikel, adverb, numeral, penanda wacana), masing-masing per 1.000 kata.

**Teori:** Mosteller & Wallace (1964) membedakan penulis federalist lewat frekuensi kata tugas; Burrows' Delta (2002) memakai 100 sampai 200 kata paling sering dan sampai kini jadi dasar authorship attribution. Pennebaker dkk. menunjukkan kata tugas membawa sebagian besar sinyal gaya dan psikologis. Graphite (2026): panjang kata dan kepadatan kata tugas adalah dua di antara sedikit fitur yang arahnya konsisten di semua model dan versi.

**Cara baca:** "kita" 19,5 per 1.000 kata pada suara A, "saya" 44,7 pada suara B, "kamu" 6,5 pada suara C. Angka itu menunjukkan siapa yang diajak bicara dan dari posisi mana. Partikel seperti "sih" dan "lho" bisa puluhan kali lebih sering pada satu penulis dan nyaris nol pada yang lain; itu perbedaan era dan register, bukan norma.

**Batas:** frekuensi kata tugas bergantung register dan era. Bandingkan dalam satu era dan satu register.

## 5. Diksi: kata isi dan kata khas (profil)

**Apa:** 40 kata isi paling sering; kata khas (overused) dan kata yang dihindari (underused) tiap kelompok dibanding gabungan kelompok lain, dengan log-likelihood (Dunning 1993).

**Teori:** keyword analysis (Scott 1997): kata "khas" bukan kata yang sering, melainkan kata yang jauh lebih sering dibanding korpus pembanding. Tanpa pembanding, "orang" dan "hari" akan mendominasi semua penulis. Log-likelihood lebih stabil daripada selisih persentase untuk kata jarang.

**Normalisasi yang diterapkan:**

1. Huruf kecil; nama diri (kapital di tengah kalimat) dikeluarkan dari analisis kata khas.
2. Klitik `-nya`, `-lah`, `-kah`, `-pun` dipisah dan dihitung sebagai kata tugas; proklitik `ku-`, `kau-` dipisah bila kata dasarnya muncul di korpus.
3. Kata ulang `kata-kata` dihitung satu token `kata`.
4. Lemma digabung hanya bila bentuk dasarnya muncul di korpus (corpus-driven): `membaca` dan `bacaan` menjadi `baca`; `merah` tetap `merah` karena `rah` bukan kata di korpus. Ini sengaja tidak memakai stemmer aturan penuh (Nazif-Adriani, Sastrawi) karena stemmer aturan sering memecah kata yang bukan hasil imbuhan.
5. Kalimat boilerplate yang muncul di banyak dokumen (pengumuman berlangganan, salam penutup) dibuang, minimal 3 dokumen atau 20% korpus.
6. Markdown dan URL dibuang.

**Cara baca:** kata khas memuat kosakata genre ("edisi", "berlangganan" pada nawala) dan kosakata pribadi (kata sapaan dan kata pengantar dialog pada penulis cerita). Pisahkan keduanya saat menulis penanda.

**Batas:** pembandingnya korpus lain di run yang sama. Untuk satu korpus, sediakan korpus pembanding sendiri (penulis lain dengan genre serupa).

## 6. Paragraf (profil)

**Apa:** rata-rata dan simpangan baku panjang paragraf (kata, kalimat); tipe pembuka (pertanyaan, dialog, orang pertama, adegan, klaim, pernyataan); tipe penutup (pertanyaan, salam, dialog, pukulan pendek ≤7 kata, pernyataan); persen paragraf berdialog; rantai leksikal (irisan kata isi antar-kalimat berurutan); persen kalimat yang dibuka kata dari kalimat sebelumnya.

**Teori:** struktur informasi given-new (Prince 1981; Firbas 1959): kalimat enak dibaca bila dibuka yang sudah dikenal dan ditutup yang baru. Rantai leksikal adalah proksi untuk itu: irisan kata isi tinggi berarti kalimat berikutnya berdiri di atas kalimat sebelumnya (Hoey 2005, lexical priming). Tipe pembuka dan penutup mengangkat tell yang hanya terlihat di struktur: pembuka formula (D1 humanizer), topic sentence di tiap paragraf (D5), penutup punchline (D2), dan yang sebaliknya, pembuka adegan dan penutup salam sebagai penanda suara.

**Cara baca:** paragraf 87 kata dan 8,6 kalimat (suara A) adalah paragraf esai; 26 kata dan 2 kalimat (suara B dan suara C) adalah paragraf pendek yang berjalan lewat dialog atau pernyataan pendek. Tiga dari sepuluh paragraf ditutup kalimat pendek tujuh kata ke bawah pada suara B dan suara C; itu ciri, bukan kebetulan.

**Batas:** tipe pembuka dan penutup adalah heuristik (daftar penanda waktu dan tempat, panjang kalimat terakhir, daftar salam). Tingkatkan daftarnya bila korpus lo memakai penanda lain.

## 7. Sikap (profil)

**Apa:** kata ganti orang per 1.000 kata; pertanyaan dan seruan per 1.000 kata; hedge (mungkin, sepertinya, agak); booster (sangat, banget, memang); interjeksi (waduh, aduh, hehe, lho); penanda opini (menurut saya, buat saya).

**Teori:** metadiscourse (Hyland 2005) memisahkan sumber interaktif (transisi, penanda) dari sikap (hedge, booster, sikap, keterlibatan pembaca). Biber (2006) memisahkan stance epistemik, sikap, dan gaya. Graphite (2026): manusia memakai I, we, you, kontraksi, dan tanda seru jauh lebih banyak daripada semua model; Jiang & Hyland (2024): ChatGPT kekurang bundle stance dan engagement. Interjeksi dihitung longgar (regex, ejaan tidak persis) karena ejaannya memang bervariasi ("aduh", "aduuuh", "aduhai") dan itu bagian dari suaranya.

**Cara baca:** "saya" 44,7 dan booster 18,6 per 1.000 kata (suara B): narator orang pertama yang menegaskan. Seruan 10,2 dan interjeksi 4,4 (suara C): ekspresif. Hedge 8,3 dan "kita" 19,5 (suara A): mengajak bernalar bersama.

## 8. Ritme tambahan (profil)

**Apa:** panjang kata rata-rata (huruf), suku kata per kata (vokal berkelompok, pendekatan bahasa Indonesia), koma per 100 kata, persen kalimat didominasi bahasa Inggris, kata bahasa Inggris per 100 kata.

**Teori:** panjang kata adalah salah satu dari sedikit fitur yang arahnya konsisten di semua model (Graphite 2026: manusia 4,9 huruf, model 5,2 sampai 5,7). Kepadatan koma memperlihatkan cara merangkai klausa: koma banyak berarti banyak sisipan dan koordinasi, bukan subordinasi. Rasio bahasa Inggris mengukur code-switching (Poplack 1980): pada tiga korpus itu 4,2 per 100 kata pada suara C, 0,3 pada suara A, 0,1 pada suara B.

**Batas:** suku kata dihitung dari vokal berkelompok, bukan kamus suku kata; cukup untuk membandingkan, tidak untuk ejaan.

## 9. Memeriksa satu draf terhadap korpusnya

`scripts/compare_draft.py` membandingkan satu atau beberapa draf dengan korpus suaranya. Tiga keluaran.

**Band.** Tiap metrik draf (rerata dan simpangan baku panjang kalimat, persen kalimat pendek dan panjang, konektor, verba ringan, merupakan, pemadat, adalah, kalimat pendek lepas, triplet, dash, penyangkalan) dicek terhadap minimum, median, dan maksimum tulisan korpus yang ≥400 kata. "Di dalam" berarti draf jatuh di antara tulisan pemilik sendiri. Ini uji paling adil untuk satu teks, karena pembandingnya dokumen-dokumen, bukan rata-rata.

**Profil.** Tingkat pemakaian draf dibandingkan dengan tingkat korpus. Untuk ukuran berupa cacah (kata ganti, konjungsi, seruan, interjeksi) dipakai rentang Poisson 95 persen untuk panjang draf: dengan laju korpus λ per 1.000 kata dan draf sepanjang W kata, diharapkan λ·W/1.000 kemunculan dengan simpangan baku √λ. Draf 500 kata tidak bisa punya "7,3 tapi per 1.000" yang presisi; ia bisa punya dua sampai enam. Untuk rerata (panjang kata, kata per paragraf) dipakai toleransi relatif 15 sampai 30 persen. Untuk persen (paragraf berdialog) dipakai ±20 poin, sebab satu paragraf sudah 12 poin pada draf delapan paragraf.

**Jarak.** Vektor 28 fitur profil (kata tugas, konjungsi per kategori, sikap, paragraf, ritme) diubah menjadi selisih logaritmik per fitur, dihaluskan dengan setengah rata-rata korpus, lalu dirata-ratakan. Hasilnya satu angka per pasangan: draf ke tiap korpus, dan korpus ke korpus sebagai pembanding. Draf yang ditulis dengan preset suara B seharusnya paling dekat ke korpus B.

**Mana yang benar-benar membedakan suara.** Kami menguji ketiganya dengan 92 potongan tulisan asli, masing-masing sekitar 500 kata, dari lima kelompok (empat penulis; satu penulis punya dua era). Tulisan yang diuji dikeluarkan dulu dari korpus pembandingnya. Pertanyaannya: dari lima kelompok, apakah alatnya menunjuk kelompok yang benar? Menebak acak benar sekitar 20 persen.

| Ukuran | Menunjuk kelompok yang benar | Seri dengan kelompok lain |
|---|---|---|
| Jarak | 73 dari 92 (79 persen) | 0 |
| Profil (jumlah baris "sesuai") | 67 dari 92 (73 persen) | 8 |
| Band (jumlah baris di dalam rentang) | 30 dari 92 (33 persen) | 30 |

Karena itu AUDIT dibaca dari jarak, lalu profil, lalu band. Band tetap berguna sebagai pagar ritme, tetapi bukan bukti bahwa suaranya cocok. Uji yang sama memberi ukuran wajar untuk profil: tulisan asli cocok dengan korpus penulisnya sendiri pada 85 persen baris (median), dan delapan dari sepuluh jatuh antara 74 dan 96 persen. Jadi skor penuh bukan sasaran. Uji ini memakai satu set penulis saja, dan akurasinya turun pada kelompok dengan sedikit tulisan.

**Batas.** Satu draf pendek punya rentang yang lebar; angkanya indikatif, bukan uji signifikansi. Genre draf (misalnya unggahan media sosial) berbeda dari genre korpus (esai, nawala), jadi sebagian yang keluar dari rentang adalah efek genre, bukan suara. Jarak merata-ratakan banyak fitur, jadi satu fitur yang jauh berbeda tidak mendominasi; ia juga tidak menunjukkan fitur mana yang menyimpang. Itu tugas tabel band dan profil.

Angka di sini tidak memutuskan. Ia menunjukkan penanda mana yang dipakai terlalu sering dan mana yang belum muncul. Pemilik suara membaca kalimatnya.

## 10. Yang sengaja tidak dihitung

- **Fitur Biber 66 leksiko-gramatikal dan T-unit** (Hunt 1965): butuh tagger dan parser bahasa Indonesia (dependensi). Hasilnya kuat untuk riset (Reinhart dkk. 2025 memakainya), tetapi menambah dependensi berat dan fiturnya sulit ditulis dengan sengaja. Ditolak untuk sekarang.
- **Perplexity, surprisal, burstiness detektor:** berguna untuk mengetahui asal teks, bukan untuk menulis. Preset tidak mengejar skor detektor (Goodhart; lihat SUMBER.md).
- **Hapax legomena, type-token ratio, MTLD:** tidak bisa dilatih; hanya untuk deteksi.
- **Nama diri:** dibuang dari kata khas; tokoh tetap (Kalis, Bapak) tetap terlihat sebagai penanda saat dibaca, bukan sebagai angka.

## 11. Dari angka ke preset

Angka tidak menulis preset. Urutannya:

1. Band dan profil memberi **rentang** dan **kandidat penanda** (kata tugas yang mencolok, konjungsi yang dominan, tipe pembuka dan penutup, kata khas).
2. Kandidat dibuktikan dengan **kalimat asli** dari korpus dan **jumlah dokumen**; tanpa itu bukan penanda.
3. Penanda ditinjau pemilik ("ya, saya memang begitu"), lalu diuji dengan menulis (UJI).
4. Angka dipakai lagi di AUDIT untuk membandingkan draf dengan rentang, lalu berhenti.

Satu kalimat untuk ditutup: angka menjawab "berapa", kalimat asli menjawab "bagaimana", pemilik menjawab "apakah memang saya".

## Rujukan

Burrows 2002; Mosteller & Wallace 1964; Scott 1997; Dunning 1993; Halliday & Hasan 1976; Halliday 2014 (clause complexing); Prince 1981; Firbas 1959; Daneš 1974; Hoey 2005; Hunston 2002; Biber 1988; Biber et al. 1999 (lexical bundles); Biber 2006 (stance); Hyland 2005 (metadiscourse); Martin & White 2005 (appraisal); Mann & Thompson 1988 (RST); Hunt 1965 (T-unit); Poplack 1980 (code-switching); Holtzman et al. 2020; Jaeger & Levy 2007; Kobak et al. 2025; Paech et al. 2025; Reinhart et al. 2025; Clark et al. 2026; Graphite "AI Tells" 2026; Terčon & Dobrovoljc 2025; Jiang & Hyland 2024; Markey et al. 2024. Tautan dan penanda mutu: `skills/preset-suara/references/SUMBER.md`.
