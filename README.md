Sistem Inventaris API

Sistem Inventaris API adalah RESTful API yang dibangun menggunakan Django dan Django REST Framework (DRF). Sistem ini dirancang untuk mengelola inventaris barang, alur peminjaman, serta pengembalian barang lengkap dengan perhitungan denda keterlambatan otomatis.

API mendukung Token Authentication dan manajemen multi-role yang terdiri dari Administrator, Pegawai, Mahasiswa, dan Umum.

---
Fitur Utama

Autentikasi & Otorisasi

  * Registrasi
  * Login
  * Logout
  * Token Authentication

Manajemen Profil User

  * Multi-role: Admin, Pegawai, Mahasiswa, Umum
  * NIP
  * Jabatan
  * Nomor telepon
  * Alamat
  * Foto profil

Manajemen Inventaris

  * CRUD barang
  * Kategori barang
  * Tracking jumlah total dan jumlah tersedia
  * Status barang

Workflow Peminjaman

  * Pengajuan peminjaman
  * Persetujuan peminjaman
  * Penolakan peminjaman
  * Pembatalan peminjaman

Workflow Pengembalian

  * Pencatatan pengembalian
  * Pengecekan kondisi barang
  * Perhitungan denda keterlambatan otomatis

Role-Based Access

  * User hanya dapat melihat riwayat peminjaman miliknya sendiri
  * Admin/Pegawai dapat mengakses data sesuai hak akses

---

Tech Stack

| Teknologi                 | Keterangan                  |
| ------------------------- | --------------------------- |
| Python                | 3.x                         |
| Django                | 4.x                         |
| Django REST Framework | Framework REST API          |
| Database              | SQLite / PostgreSQL / MySQL |
| Authentication        | DRF Token Authentication    |

---

Instalasi & Setup Lokal

 1. Clone Repository

```bash
git clone https://github.com/username-anda/sistem-inventaris-api.git
cd sistem-inventaris-api
```

 2. Buat Virtual Environment

# Windows

```bash
python -m venv venv
venv\Scripts\activate
```

# Mac / Linux

```bash
python -m venv venv
source venv/bin/activate
```

 3. Install Dependencies

Pastikan file `requirements.txt` tersedia di dalam project.

```bash
pip install -r requirements.txt
```

 4. Setup Database

Jalankan migrasi database:

```bash
python manage.py migrate
```

 5. Buat Superuser

Buat akun administrator untuk mengakses Django Admin:

```bash
python manage.py createsuperuser
```

Ikuti instruksi yang muncul di terminal.

 6. Jalankan Development Server

```bash
python manage.py runserver
```

Server akan berjalan pada:

```text
http://localhost:8000/
```

Django Admin dapat diakses melalui:

```text
http://localhost:8000/admin/
```

---

Autentikasi

API menggunakan Token Authentication.

Semua endpoint membutuhkan token kecuali:

* Register
* Login

Token dikirim melalui HTTP Header:

```http
Authorization: Token <YOUR_AUTH_TOKEN>
```

Contoh:

```http
Authorization: Token 123456789abcdef
```

---

# 📡 API Endpoints Documentation

Base URL:

```text
http://localhost:8000/api/
```

---

Autentikasi (Auth)

| Method | Endpoint          | Deskripsi                   | Auth     |
| ------ | ----------------- | --------------------------- | -------- |
| `POST` | `/auth/register/` | Registrasi user baru        | Public   |
| `POST` | `/auth/login/`    | Login dan mendapatkan Token | Public   |
| `POST` | `/auth/logout/`   | Logout dan menghapus Token  | Required |

---

Manajemen Barang (Inventory)

| Method      | Endpoint        | Deskripsi                       | Auth     |
| ----------- | --------------- | ------------------------------- | -------- |
| `GET`       | `/barang/`      | Mendapatkan daftar semua barang | Required |
| `POST`      | `/barang/`      | Menambahkan barang baru         | Required |
| `GET`       | `/barang/<pk>/` | Mendapatkan detail barang       | Required |
| `PUT/PATCH` | `/barang/<pk>/` | Memperbarui data barang         | Required |
| `DELETE`    | `/barang/<pk>/` | Menghapus barang                | Required |

---

Peminjaman (Borrowing)

| Method      | Endpoint                    | Deskripsi                                      | Auth             |
| ----------- | --------------------------- | ---------------------------------------------- | ---------------- |
| `GET`       | `/peminjaman/`              | List peminjaman (User: miliknya, Admin: semua) | Required         |
| `POST`      | `/peminjaman/`              | Mengajukan peminjaman barang                   | Required         |
| `GET`       | `/peminjaman/<pk>/`         | Mendapatkan detail peminjaman                  | Required         |
| `PUT/PATCH` | `/peminjaman/<pk>/`         | Memperbarui data peminjaman                    | Required         |
| `DELETE`    | `/peminjaman/<pk>/`         | Membatalkan/menghapus peminjaman               | Required         |
| `POST`      | `/peminjaman/<pk>/approve/` | Menyetujui peminjaman                          | Required (Admin) |
| `POST`      | `/peminjaman/<pk>/reject/`  | Menolak peminjaman                             | Required (Admin) |

---

Pengembalian (Returning)

| Method      | Endpoint              | Deskripsi                          | Auth     |
| ----------- | --------------------- | ---------------------------------- | -------- |
| `GET`       | `/pengembalian/`      | Mendapatkan daftar pengembalian    | Required |
| `POST`      | `/pengembalian/`      | Mencatat pengembalian barang       | Required |
| `GET`       | `/pengembalian/<pk>/` | Mendapatkan detail pengembalian    | Required |
| `PUT/PATCH` | `/pengembalian/<pk>/` | Memperbarui data pengembalian      | Required |
| `DELETE`    | `/pengembalian/<pk>/` | Membatalkan/menghapus pengembalian | Required |

---

Contoh Request

Contoh berikut dapat digunakan menggunakan cURL atau diterapkan pada Postman.

 Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "password123"
  }'
```

Contoh response:

```json
{
  "token": "YOUR_AUTH_TOKEN"
}
```

Gunakan token tersebut untuk request yang membutuhkan autentikasi.

---

 Ajukan Peminjaman

```bash
curl -X POST http://localhost:8000/api/peminjaman/ \
  -H "Authorization: Token <YOUR_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "barang": 1,
    "jumlah": 2,
    "tanggal_pinjam": "2026-08-02T10:00:00Z",
    "tanggal_kembali_rencana": "2026-08-09T10:00:00Z",
    "keterangan": "Untuk acara kampus"
  }'
```

---

Database Models

 UserProfile

Ekstensi dari Django User yang menyimpan informasi tambahan pengguna:

* NIP
* Nomor Telepon
* Alamat
* Jabatan
* Role
* Foto Profil

 Barang

Menyimpan data inventaris barang, termasuk:

* Nama barang
* Kategori
* Jumlah total
* Jumlah tersedia
* Status barang

Contoh status:

```text
Tersedia
Dipinjam
Rusak
```

 Peminjaman

Menyimpan transaksi peminjaman yang terhubung dengan User dan Barang.

Workflow peminjaman:

```text
Menunggu
    ↓
Disetujui
    ↓
Dipinjam
    ↓
Dikembalikan
```

 Pengembalian

Menyimpan transaksi pengembalian barang, termasuk:

* Tanggal pengembalian
* Kondisi barang
* Keterlambatan
* Denda

Denda keterlambatan dihitung secara otomatis berdasarkan keterlambatan pengembalian.

---

Konfigurasi Media File

Karena project menggunakan `ImageField` dan `FileField` untuk foto profil, gambar barang, dan surat permohonan, diperlukan konfigurasi Media Files.

 `settings.py`

Tambahkan:

```python
import os
from pathlib import Path

MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

---

 `urls.py`

Pada `urls.py` utama project:

```python
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # URL patterns lainnya
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
```

Dengan konfigurasi tersebut, file yang di-upload akan disimpan pada folder:

```text
media/
```

---

Struktur Project

Contoh struktur project:

```text
sistem-inventaris-api/
│
├── manage.py
├── requirements.txt
├── db.sqlite3
│
├── media/
│   ├── profile/
│   └── barang/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── users/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── barang/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── peminjaman/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
└── pengembalian/
    ├── models.py
    ├── serializers.py
    ├── views.py
    └── urls.py
```

---

Testing API

API dapat diuji menggunakan:

* Postman
* cURL
* Django REST Framework Browsable API

Pastikan server Django sedang berjalan:

```bash
python manage.py runserver
```

Kemudian akses:

```text
http://localhost:8000/api/
```

---

Status Project

Development

Project masih dalam tahap pengembangan dan dapat dikembangkan lebih lanjut dengan fitur seperti:

* Swagger / OpenAPI Documentation
* Pagination
* Search & Filtering
* Dashboard Admin
* Email Notification
* QR Code untuk barang
* Riwayat aktivitas
* Export laporan ke PDF/Excel

---

Author

Pelangi Ramadhani

> Sistem Inventaris API — RESTful API untuk manajemen inventaris, peminjaman, dan pengembalian barang.
