# Isi preset, dan cara agent memakainya

Dokumen ini menjawab tiga pertanyaan: kenapa agent perlu preset, apa isi berkasnya, dan apa yang terjadi saat agent memakainya. Cara membuatnya ada di [PANDUAN](PANDUAN.md). Teori di balik ukurannya ada di [TEORI-UKUR](TEORI-UKUR.md).

Contohnya memakai preset suara target Pidi Baiq, era 2013, yang diukur dari tulisan di blognya. Draf contoh di sini ditulis agent, bukan oleh beliau, dan repo ini tidak berafiliasi dengannya. Berkas presetnya tidak ikut repo.

## Singkatnya

- Preset adalah satu berkas Markdown tentang cara satu orang menulis pada satu era.
- Isinya tiga hal: **angka** (seberapa panjang, seberapa sering), **penanda** (kebiasaan, dengan kalimat asli sebagai bukti), dan **daftar larangan** (yang tidak pernah orang itu tulis).
- Agent membacanya sebelum menulis, lalu mengukur drafnya sesudah menulis.
- Modelnya tidak dilatih ulang. Preset hanya bacaan. Tanpa dibaca, tidak ada efeknya.

## Kenapa perlu preset

Tanpa petunjuk, agent menulis dengan gaya rata-rata: rapi, aman, dan bisa ditulis siapa saja. Ada tiga cara umum untuk mengatasinya, dan masing-masing punya lubang.

| Cara | Yang terjadi |
|---|---|
| Bilang "tulis yang santai tapi tajam" | "Santai" punya kamu dan "santai" punya agent berbeda, dan tidak ada yang bisa diperiksa |
| Bilang "tulis seperti si A" | agent meniru kesan umum tentang si A, biasanya ciri yang paling mencolok, lalu berlebihan |
| Tempel dua atau tiga contoh tulisan | topik dan kalimatnya ikut terbawa, dan kebiasaan yang jarang muncul tidak kelihatan |

Preset menutup lubang itu dengan bukti. Setiap kebiasaan punya kalimat asli dan jumlah dokumen, jadi bisa dibantah: "ya, saya memang begitu" atau "nggak, saya tidak pernah begitu".

## Bedanya di tulisan

Dua draf di bawah memakai fakta yang sama tentang Bulan yang menjauh.

**Tanpa preset:**

> Orbit Bulan melebar. Sebagai gantinya putaran Bumi melambat, dan panjang hari bertambah sekitar 2 milidetik per abad.
>
> Menurut hitungannya, sehari pada masa itu berlangsung 21,9 jam, dengan ketidakpastian 0,4 jam. Setahun berisi sekitar 400 hari, lebih atau kurang tujuh.

**Dengan preset Pidi Baiq:**

> Kalau bumi muternya jadi pelan maka hari jadi tambah panjang kira-kira 2 milidetik setiap seratus tahun. Kamu jangan senang dulu. Itu gak akan cukup buat dipakai tidur lagi.
>
> "Kasihan ya orang dulu," kata Mang Dadang. "Setahun 400 hari. Nunggu THR-nya pasti lama."
>
> "Waktu itu belum ada orang, Mang."
>
> "Oh. Ya syukur atuh."

Faktanya tidak berubah. Yang berubah siapa yang menyampaikannya, kepada siapa, dan dengan muka selurus apa. Mang Dadang dan adegannya rekaan.

## Isi berkasnya

Satu preset bernama `suara-<siapa>-era-<rentang>.md`. Bagian atasnya identitas, sisanya tujuh bagian.

| Bagian | Isinya | Gunanya untuk agent |
|---|---|---|
| Identitas | siapa, era, status, cocok untuk apa, tidak cocok untuk apa | memutuskan boleh dipakai atau tidak |
| 0. Korpus | tulisan mana yang diukur, mana yang dikeluarkan, dan alasannya | tahu seberapa kuat buktinya |
| 1. Rentang angka | nilai terendah, tengah, dan tertinggi dari tulisan aslinya | batas ritme |
| 2. Penanda suara | kebiasaan, kalimat asli, jumlah dokumen | bahan utama saat menulis |
| 3. Bukan suara ini | pola yang tidak ada di korpus | daftar yang harus dibuang |
| 4. Contoh penerapan | paragraf sebelum dan sesudah | melihat hasil jadinya |
| 5. Yang masih kurang | jenis tulisan atau era yang belum terwakili | tahu kapan harus ragu |
| 6. Cara pakai | urutan memakai dan memeriksa | prosedur |

### Rentang angka

Contoh dari 10 tulisan yang panjangnya 400 kata ke atas:

| Ukuran | Terendah | Tengah | Tertinggi |
|---|---|---|---|
| Rata-rata panjang kalimat (kata) | 11,1 | 12,5 | 18,0 |
| Kalimat 10 kata ke bawah (persen) | 19,2 | 48,2 | 67,0 |

Artinya bukan "tulislah kalimat 12,5 kata". Artinya: kalau tiga perempat kalimat di draf itu pendek-pendek, itu bukan ritme beliau, walaupun terasa seperti orang ngobrol. Percobaan pertama draf Bulan ini jatuh di situ, lalu kalimat ceritanya disambung. Rentang adalah pagar, bukan sasaran.

### Penanda suara

Satu penanda terdiri dari kebiasaan, bukti, dan tingkat keyakinan. Contoh:

> **Pembaca diajak bicara dengan "kamu" [K]**
>
> "Itu gerbang, kalau kamu mau tahu, dibangun asal saja" (Pidi Baiq, Air Lembang Panas)

Dari penanda itulah lahir kalimat "Kamu jangan senang dulu" di draf Bulan tadi. Yang dipinjam caranya menyapa pembaca. Kalimat aslinya tidak disalin.

| Tanda | Arti | Dipakai untuk tulisan baru? |
|---|---|---|
| **[K]** | ada di tiga dokumen atau lebih | ya |
| **[S]** | bertahan dari awal sampai akhir era | ya |
| **[K-era]** | khas era itu | hanya untuk meniru era itu |
| **[T]** | baru satu dokumen | hati-hati |
| **[X]** | dulu ada, sekarang hilang | tidak |

### Bukan suara ini

Daftar ini sama pentingnya dengan penanda. Di korpus Pidi Baiq yang diukur, "Selain itu", "Oleh karena itu", dan "merupakan" tidak muncul sekali pun. Kalau kata-kata itu ada di draf, yang bicara modelnya, bukan beliau.

## Apa yang dilakukan agent

Misalnya kamu mengetik `/skill:preset-suara pakai suara-kamu-era-2018-2024: <topik, pembaca, fakta>`.

1. **Memilih.** Agent memakai preset yang kamu sebut. Kalau kamu tidak menyebut apa-apa, ia hanya boleh memakai preset suaramu sendiri yang era dan jenis tulisannya cocok. Suara orang lain tidak pernah dipilih otomatis. Tidak ada yang cocok? Ia menulis netral dan mengatakannya.
2. **Membaca aturan dasar.** `tulis-inti` lebih dulu: larangan gaya robot dan kaidah bahasa Indonesia.
3. **Membaca preset.** Kalau keduanya bertentangan, preset menang, tetapi hanya untuk hal yang disebut di preset itu.
4. **Mengunci fakta.** Angka, nama, dan kutipan tidak boleh berubah demi suara.
5. **Menulis.** Agent memilih penanda yang diminta oleh isinya. Tidak ada kuota, karena menjejalkan semua penanda membuat karikatur.
6. **Mengukur.** Lewat mode AUDIT, skrip membandingkan draf dengan tulisan asli: paling dekat ke suara siapa, kebiasaan apa yang kurang atau berlebihan, dan apakah ritmenya masuk rentang.
7. **Menyerahkan ke kamu.** Masuk rentang, berhenti. Yang memutuskan "ini kayak saya" tetap kamu.

## Kenapa angka saja tidak cukup

Ini hasil ukur dua draf Bulan tadi terhadap tulisan asli Pidi Baiq:

| Ukuran | Tanpa preset | Dengan preset |
|---|---|---|
| Ukuran ritme yang masuk rentang | 14 dari 14 | 14 dari 14 |
| Kebiasaan kata yang sesuai | 19 dari 27 | 23 dari 27 |
| Suara terdekat dari lima korpus | penulis lain | Pidi Baiq |

Di ukuran ritme, dua-duanya seri. Bedanya baru kelihatan di kebiasaan kata, dan paling jelas saat dibaca orang yang mengenal suaranya. Karena itu preset baru berstatus `aktif` setelah lolos UJI: seseorang membaca drafnya dan menilai sendiri. Untuk suaramu, orang itu kamu. Untuk suara target, pembaca lamanya. Ini satu contoh, bukan bukti umum.

## Batasnya

- Preset menangkap **cara** menulis. Pengalaman, pendapat, dan cerita tetap harus datang dari kamu.
- Preset mewakili satu era. Gaya orang berubah, dan preset lama tidak ikut berubah.
- Korpus tipis menghasilkan preset yang rapuh. Minimal 10 tulisan dan 10.000 kata.
- Suara orang lain dipakai untuk belajar dan untuk tulisanmu sendiri. Jangan menerbitkan atas nama mereka.
