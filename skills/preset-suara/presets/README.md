# Preset

Satu berkas per orang per era: `suara-<siapa>-era-<rentang>.md`. Isinya mengikuti `../template/suara-template.md`. Prosedur membuatnya di `../README.md` (mode KALIBRASI), prosedur menilainya di mode UJI.

## Menambah preset

1. Siapkan korpus di luar skill, misalnya `~/workspaces/preset-suara-corpus-<nama>/corpus/<nama>/`. Satu berkas per tulisan, frontmatter lengkap, tulisan tanpa AI.
2. Jalankan mode KALIBRASI. Hasilnya berkas DRAFT di folder ini.
3. Pemilik menyetujui atau menolak tiap penanda (README langkah 8).
4. Jalankan mode UJI dengan satu brief nyata. Ubah `status` menjadi `aktif` setelah UJI selesai.

## Jenis di frontmatter

| `jenis` | Arti | Dipilih otomatis? |
|---|---|---|
| `suara sendiri` | korpus tulisan pemakai sendiri, era tertentu | ya, bila era dan register cocok |
| `suara target` | suara orang lain yang ingin dipelajari pemakai (penulis favorit, mentor) | tidak; hanya kalau disebut namanya |

Preset `suara target` untuk latihan dan tulisan milik pemakai. Bukan untuk menerbitkan atas nama pemilik suara atau meniru identitasnya.

## Status di frontmatter

| Status | Arti |
|---|---|
| `DRAFT` | belum ditinjauan pemilik; boleh dipakai untuk UJI, tidak untuk tulisan final |
| `aktif` | lolos tinjauan dan UJI; dipakai untuk tulisan final |
| `usang` | era berlalu; disimpan sebagai contoh, tidak dipilih otomatis |

## Era

Style berubah. Jangan memperbarui preset lama dengan tulisan baru; buat preset era baru dari korpus era itu. Tulisan yang disetujui pemilik di UJI, setelah suntingannya, adalah korpus alami untuk era berikutnya. Penanda [K-era] dan [X] pada preset lama bukan target untuk era baru.

## Privasi

Preset memuat kalimat asli dari tulisan pemiliknya. `.gitignore` repo ini mengabaikan `presets/suara-*.md`: mesin (prosedur, template, skrip) publik, preset tinggal di mesin masing-masing. `suara-ans-era-pra-2025.md` adalah milik Ans, `suara sendiri`, berstatus aktif (UJI 01 selesai 15 Des 2026).
