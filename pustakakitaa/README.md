# 📚 PustakaKita

Aplikasi manajemen perpustakaan sederhana dengan arsitektur **Client-Server** menggunakan Python, **Object-Oriented Programming (OOP)**, **Flask** (REST API) sebagai server, dan **Streamlit** sebagai client.

Dibuat untuk memenuhi tugas mata kuliah **DM185 - Pemrograman Berorientasi Objek**, D3 Manajemen Informatika, Universitas AMIKOM Yogyakarta.

## Fitur
- **Dashboard Analitik**: ringkasan total koleksi buku, anggota aktif, buku sedang dipinjam, dan transaksi terlambat, lengkap dengan laporan detail per kategori
- **Katalog Buku (CRUD)**: tambah, lihat, ubah, dan hapus data buku beserta stok eksemplarnya
- **Daftar Anggota (CRUD)**: pendaftaran, pengubahan, dan penghapusan data anggota perpustakaan
- **Sirkulasi Peminjaman**: pencatatan peminjaman buku baru, proses pengembalian, serta perhitungan denda keterlambatan otomatis (Rp 2.000/hari)

## Struktur Proyek
```
putakakita/
├── server/
│   ├── server.py             # Server REST API (Flask) + class OOP (Person, Member, LibraryItem, Book, Loan)
│   └── pustakakita_db.json   # File database (dibuat & dikelola otomatis oleh server)
├── client/
│   └── client.py             # Client antarmuka web (Streamlit)
├── requirements.txt
└── README.md
```

## Cara Menjalankan

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Jalankan server (REST API) di terminal pertama:
   ```bash
   cd server
   python server.py
   ```
   Server berjalan di `http://127.0.0.1:5000`

3. Jalankan client (Streamlit) di terminal kedua (folder terpisah dari terminal server):
   ```bash
   cd client
   streamlit run client.py
   ```
   Client berjalan di `http://localhost:8501`

> **Catatan:** Server dan client harus dijalankan bersamaan di dua terminal yang berbeda. Jika server dimatikan, client akan menampilkan status "Sistem Offline".

## Database
Data buku, anggota, dan transaksi disimpan di `server/pustakakita_db.json`. File ini dibuat otomatis saat server pertama kali dijalankan (berisi data contoh). Jika file ini dihapus, server akan membuatnya kembali dari awal dengan data contoh default — seluruh data yang sudah ditambahkan sebelumnya akan hilang.

## Konsep OOP yang Diterapkan
- **Class & Object**: `Person`, `Member`, `LibraryItem`, `Book`, `Loan`, `DatabaseManager`
- **Encapsulation**: atribut private (`__name`, `__total_copies`, dst) diakses lewat `property` (getter/setter)
- **Inheritance**: `Member` mewarisi `Person`; `Book` mewarisi `LibraryItem`
- **Polymorphism**: method `get_details()` di-override berbeda antara `LibraryItem` dan `Book`

## Author
Nur Indah Rahmawati dan Zahra Fitraia Amalia - D3 Manajemen Informatika, Universitas AMIKOM Yogyakarta