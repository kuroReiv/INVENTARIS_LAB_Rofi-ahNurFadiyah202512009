<img width="1296" height="1213" alt="Maskot Kucing Bersayap Iventaris Lab (1)" src="https://github.com/user-attachments/assets/3a37a15c-d35f-4872-a1ed-1c37ef5160fa" />

<h1 align="center">Iventaris Lab</h1>

<p align="center">Aplikasi desktop pengelolaan aset laboratorium<br>
Python • Tkinter/ttk • SQLite • OOP</p>

---

## 🐈‍⬛Tentang Aplikasi

Iventaris Lab membantu mencatat dan memantau aset laboratorium, mulai dari perangkat elektronik, peralatan praktikum, sampai bahan habis pakai. Aplikasi ini dibuat untuk tugas UAS Pemrograman Berorientasi Objek.

Database-nya berupa satu file SQLite, sehingga tidak perlu memasang server database.

## 🐈‍⬛Fitur

- **Dashboard:** total aset, aset aktif, aset rusak atau perlu perawatan, total nilai perolehan, komposisi kategori, kondisi aset, dan aktivitas terbaru.
- **Kelola aset:** tambah, lihat detail, edit, dan hapus, dengan pencarian serta filter jenis dan kondisi.
- **Laporan:** filter kategori dan tahun pengadaan, lalu ekspor ke CSV, Excel, atau PDF.
- **Backup:** ekspor seluruh database ke file `.sql`.
- **Tampilan:** tema langit malam, splash screen, dan popup bermaskot.

## 🐈‍⬛Cara Menjalankan

Butuh Windows 10/11 dan Python 3.10 atau lebih baru.

```bash
pip install -r requirements.txt
python main.py
```

Pada halaman login, isi username dan password apa saja. Login ini hanya untuk mencatat nama pengguna yang tampil di aplikasi, **bukan pengaman data**.

## 🐈‍⬛Penerapan OOP

| Konsep | Penerapan | File |
|---|---|---|
| **Abstraction** | `Asset` adalah abstract base class dengan `@abstractmethod calculation_summary()` | `models.py` |
| **Inheritance** | `ElectronicAsset`, `LabEquipmentAsset`, dan `ConsumableAsset` mewarisi `Asset` lewat `super()`. `IventarisApp` mewarisi `tk.Tk` | `models.py`, `gui.py` |
| **Polymorphism** | Tiap subclass punya `calculation_summary()` sendiri | `models.py` |
| **Encapsulation** | Atribut private `__code`, `__name`, `__quantity`, `__price` diakses lewat `@property`, dan setter memvalidasi nilainya | `models.py` |
| **Composition** | `IventarisApp` memiliki objek `AssetDatabase` | `gui.py` |
| **Dunder method** | `__init__` dan `__str__` | `models.py` |
| **Collection of objects** | `list_assets()` mengembalikan list objek subclass `Asset` | `database.py` |

### 🐈‍⬛Perhitungan per Kategori (Polymorphism)

| Class | Hasil `calculation_summary()` |
|---|---|
| `ElectronicAsset` | Penyusutan garis lurus dan nilai buku |
| `LabEquipmentAsset` | Nilai total dan rekomendasi pemeliharaan |
| `ConsumableAsset` | Sisa stok (awal + masuk − keluar) dan peringatan stok menipis |

### 🐈‍⬛Custom Exception

```text
Exception
└── InvalidAssetError
    ├── DuplicateAssetError      (kode aset sudah dipakai)
    ├── InvalidQuantityError     (jumlah atau stok tidak valid)
    └── InsufficientStockError   (stok keluar melebihi persediaan)
```

Proses simpan data (`save_asset` di `gui.py`) memakai `try-except-else-finally`, sehingga kesalahan tampil sebagai pesan tanpa menutup aplikasi.

## 🐈‍⬛Struktur Proyek

```text
iventaris_lab/
├── main.py            # titik masuk aplikasi
├── gui.py             # antarmuka Tkinter
├── models.py          # class aset
├── exceptions.py      # custom exception
├── database.py        # CRUD SQLite
├── assets/
│   ├── mascot.png
│   └── app.ico
├── requirements.txt
├── build.bat          # membuat .exe
└── installer.iss      # membuat installer
```

## 🐈‍⬛Membuat Installer

1. Jalankan `build.bat` untuk membuat aplikasi `.exe` dengan PyInstaller.
2. Buka `installer.iss` dengan [Inno Setup](https://jrsoftware.org/isdl.php), lalu pilih **Build → Compile**.
3. Hasilnya ada di `installer/Setup_IventarisLab.exe`.

## 🐈‍⬛Tampilan aplikasi
1. Halaman login😺
   <img width="1920" height="1080" alt="Screenshot 2026-12-30 120256" src="https://github.com/user-attachments/assets/aec34a30-ad91-4463-a660-b2556aa35b92" />

3. Dashboard😼
   <img width="1920" height="1080" alt="Screenshot 2026-12-30 120327" src="https://github.com/user-attachments/assets/08ebe94e-6670-4cc7-997f-79fb144a40e4" />

5. Tambah Aset😸
   <img width="1920" height="1080" alt="Screenshot 2026-12-30 120335" src="https://github.com/user-attachments/assets/0a345cc6-51fd-45f0-bfaf-de54b9348834" />

7. Data Aset😽
   <img width="1920" height="1080" alt="Screenshot 2026-12-30 120341" src="https://github.com/user-attachments/assets/ec2a9055-9deb-4d1e-afac-8b128311de59" />

9. Laporan😾
   <img width="1920" height="1080" alt="Screenshot 2026-12-30 120349" src="https://github.com/user-attachments/assets/4af74a25-76dc-4a67-a897-9d0338c3e23c" />
 
11. Pengaturan🙀
    <img width="1920" height="1080" alt="Screenshot 2026-12-30 120355" src="https://github.com/user-attachments/assets/25d62e87-ea9b-47b9-866d-07acc8eefc26" />
