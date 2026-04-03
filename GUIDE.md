# Panduan Penggunaan Sistem Ticketing Leutik.com

Leutik.com adalah sistem manajemen tiket acara skala besar berbasis microservices yang dirancang untuk menangani hingga 50.000 peserta dengan fitur real-time scan dan pencegahan penipuan (fraud prevention).

---

## 1. Prasyarat Sistem
Pastikan perangkat Anda telah terinstal:
- **Python 3.9+**
- **PostgreSQL** (Database utama)
- **Redis** (Untuk kecepatan validasi status scan di gerbang)
- **Laragon/XAMPP** (Opsional, untuk manajemen database lokal)

---

## 2. Persiapan & Instalasi

### Langkah 1: Instalasi Dependensi
Jalankan perintah berikut di terminal pada direktori root projek:
```bash
pip install -r requirements.txt email-validator requests python-jose[cryptography] psycopg2-binary
```

### Langkah 2: Konfigurasi Database
Edit file `.env` dan pastikan kredensial database sesuai dengan setup lokal Anda:
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=leutikdb
DB_USER=user-leutik
DB_PASS=J5CjH!W#2s0iy1
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Langkah 3: Inisialisasi Database
Jalankan script untuk membuat tabel dan view monitoring:
```bash
python -m services.setup_db
```

---

## 3. Cara Menjalankan Aplikasi

Anda bisa menjalankan semua microservices sekaligus menggunakan script helper:
```bash
python run_all_services.py
```

**Daftar Service & Port:**
- **Auth Service**: `http://localhost:8001` (Registrasi & Login)
- **Event Service**: `http://localhost:8002` (Manajemen Acara)
- **Order Service**: `http://localhost:8003` (Proses Pembelian & Pembayaran)
- **Ticketing Service**: `http://localhost:8004` (Generasi Tiket PDF & Wristband)
- **Scanning Service**: `http://localhost:8005` (Validasi di Gerbang)
- **Fraud Service**: `http://localhost:8006` (Monitoring & Alert Penipuan)

---

## 4. Alur Kerja Pengguna (Standard Operating Procedure)

### Tahap 1: Akun & Acara
1. **Registrasi Pengguna**: Kirim POST ke `/register` di port 8001 untuk mendapatkan Token JWT.
2. **Membuat Event**: Gunakan token Admin untuk membuat event baru melalui port 8002 di `/events`.

### Tahap 2: Pembelian & Tiket
3. **Pembelian**: Cari ID kategori tiket dari Event Service, lalu kirim POST ke port 8003 `/purchase`.
4. **Generasi Tiket**: Setelah bayar, generate tiket melalui port 8004 di `/generate-tickets/{order_id}`.
5. **Redeem Wristband**: Di lokasi acara, tukarkan kode tiket dengan wristband fisik melalui port 8004 di `/redeem`.

### Tahap 3: Validasi di Lokasi (Gate)
6. **Check-in**: Scan serial wristband di gerbang menggunakan port 8005 di `/scan` dengan direction `in`.
7. **Pencegahan Duplikat**: Jika wristband yang sama di-scan lagi tanpa check-out, sistem akan menolak (Status 400).
8. **Check-out**: Gunakan port 8005 di `/scan` dengan direction `out` saat peserta keluar.

---

## 5. QA & Load Testing

Untuk memastikan sistem siap digunakan, Anda dapat menjalankan script pengujian yang telah disediakan:

### Pengujian Otomatis (QA Suite)
Menjalankan skenario dari registrasi hingga scan gate secara berurutan:
```bash
python automated_qa_test.py
```

### Pengujian Beban (Load Test)
Simulasi ribuan user menggunakan **k6**:
```bash
k6 run load_test_k6.js
```
Atau menggunakan **Locust**:
```bash
locust -f load_test_locust.py
```

---

## 6. Monitoring & Keamanan
- **Dashboard Monitoring**: Pantau okupansi gerbang secara real-time di `http://localhost:8005/monitoring`.
- **Alert Penipuan**: Cek aktivitas mencurigakan di `http://localhost:8006/alerts`.

> [!IMPORTANT]
> Pastikan service **Redis** selalu berjalan sebelum memulai Scanning Service untuk mencegah error validasi gerbang.
