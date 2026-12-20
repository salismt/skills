# Ringkasan Bukti: <judul singkat modus, mis. "Penipuan Mengatasnamakan DJP dengan Aplikasi Pencuri Data Perbankan">

**Dibuat:** <tanggal>.
**Untuk:** Direktorat Tindak Pidana Siber Bareskrim Polri / Patrolisiber. Tembusan: IASC OJK, <bank terkait>, <instansi yang dicatut>.
**Korban:** <nama korban> (pemilik perangkat <merek/model> dan akun yang dihubungi).
**Pelapor/pendamping teknis:** <hubungan dengan korban>.

Semua waktu dalam **<WIB/WITA/WIT>**. Setiap berkas bukti dicatat dengan hash SHA-256 (lihat bagian 6). Analisis teknis lengkap ada di `<path laporan teknis>`.

---

## 1. Ringkasan kejadian

<3–6 kalimat: siapa menghubungi lewat apa (email, WA, telepon), dalih yang dipakai, apa yang diminta dilakukan korban (unduh aplikasi, bayar QRIS, beri izin), apa kemampuan aplikasi atau tujuan pelaku, kapan korban sadar, dan apa yang sudah dilakukan (blokir, hapus malware, amankan bukti).>

## 2. Kronologi

| Waktu | Kejadian | Sumber |
|---|---|---|
| <tgl jam> | <kejadian> | <Email / Chat / IMG-xxxx / Ponsel (adb) / Bukti bayar> |

## 3. Identitas dan sarana pelaku

### 3a. Nomor, akun dan email

- **Nomor:** <nomor> (prefiks operator <operator>). <apakah sudah ada laporan publik>
- **Email pengirim:** <alamat>. Hasil SPF/DKIM/DMARC <pass/fail>, artinya <akun webmail asli / domain palsu>. Message-ID: <…>. Zona waktu header `Date`: <…>.

### 3b. Persona dan dokumen palsu

- **Nama yang dipakai:** <persona>.
- **Tanda pemalsuan:** <misalnya NIP: kode jenis kelamin tidak cocok, pangkat mustahil, tanggal tidak konsisten>.
- *Foto dan nama dalam dokumen palsu kemungkinan milik orang lain yang tidak terlibat. Mohon tidak disebarluaskan.*

### 3c. Jejak transaksi (jika ada)

| Field | Nilai |
|---|---|
| Jenis QR / transfer | <statis/dinamis, nominal> |
| Acquirer / PJP | <…> |
| Merchant PAN / Merchant ID / NMID | <…> |
| Nama dan kota merchant | <…> |
| Terminal ID / Ref No / waktu | <…> |

**Dugaan:** <tafsiran, ditandai sebagai dugaan, dan siapa yang dapat memastikannya>.

### 3d. Data pribadi korban yang dimiliki pelaku

<daftar jenis data (bukan nilainya), kemungkinan sumber (ditandai dugaan), dan langkah penelusuran>

### 3e. Infrastruktur teknis

| Peran | Nilai |
|---|---|
| Situs penyebar | <domain, penyedia, tanggal daftar> |
| Server kendali (C2) | <host → IP, port, pemilik blok IP> |
| Lainnya | <…> |

## 4. Analisis singkat malware (jika ada)

<tahapan, kemampuan yang ditemukan dalam kode, konfigurasi C2 yang didekripsi. Tegaskan bahwa analisis dilakukan statis tanpa interaksi dengan server pelaku.>

## 5. Kerugian dan risiko

- **Kerugian yang diketahui:** <nominal, referensi>.
- **Risiko:** <rentang waktu perangkat terkompromi; akun yang perlu diperiksa bank>.
- **Risiko lanjutan:** <penyalahgunaan identitas, pinjol>.

## 6. Barang bukti

| Berkas | SHA-256 |
|---|---|
| <nama berkas, keterangan singkat> | `<hash>` |

## 7. Bukti yang masih perlu diamankan korban

1. <mis. riwayat panggilan, riwayat browser, mutasi rekening, sebelum reset pabrik>

## 8. Permohonan penelusuran (oleh penyidik)

| Pihak | Data yang dapat diminta |
|---|---|
| <operator> | <data pelanggan dan CDR nomor …> |
| <Meta / Google / acquirer / bank / Cloudflare / registrar / hosting / instansi> | <…> |

**Ketentuan yang dapat dipertimbangkan penyidik:** UU ITE (akses ilegal; manipulasi informasi elektronik seolah otentik; berita bohong yang merugikan konsumen); KUHP (penipuan; pemalsuan surat).

## 9. Kanal pelaporan paralel

- **IASC OJK**
- **aduannomor.id**
- **<instansi yang dicatut>**
- **<bank>**
- **Laporan di aplikasi WhatsApp**
