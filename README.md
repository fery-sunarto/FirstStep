# FirstStep 🌱

**#MulaiAjaDulu** — aplikasi web produktivitas yang membantu mahasiswa mengatasi hambatan psikologis saat memulai dan menyelesaikan tugas akademik.

Proyek Tugas Dasar-Dasar Pemrograman 1 (DDP 1) — Universitas Indonesia.

## Tentang FirstStep

Banyak mahasiswa bukan malas, tetapi kesulitan untuk memulai tugas. Beban pekerjaan yang terasa terlalu besar, motivasi yang rendah, ketakutan terhadap hasil yang tidak sempurna, dan kebingungan menentukan langkah pertama sering kali membuat tugas tertunda.

Aplikasi to-do list biasa hanya membantu mencatat tugas, tetapi belum tentu membantu pengguna mengatasi hambatan tersebut.

FirstStep berfokus pada alasan pengguna sulit memulai. Pengguna dapat mengidentifikasi hambatan yang sedang dialami dan mendapatkan rekomendasi strategi serta langkah-langkah kecil untuk mulai mengerjakan tugas.

## Hambatan yang Ditangani

| Hambatan | Deskripsi |
|---|---|
| Task Overwhelm | Merasa tugas terlalu besar dan bingung harus mulai dari mana. |
| Motivation Deficit | Kehilangan motivasi untuk mulai mengerjakan tugas. |
| Perfectionism | Takut hasil pekerjaan tidak sempurna sehingga terus menunda. |
| Decision Paralysis | Kesulitan menentukan langkah karena terlalu banyak pilihan. |

## Fitur

- Psychological Check-in: Mengidentifikasi satu atau lebih hambatan yang dialami pengguna.
- Hybrid Recommendation System: Menghasilkan rekomendasi menggunakan rule-based system dan Google Gemini AI.
- Micro-task Generator: Memecah tugas menjadi langkah-langkah kecil berdurasi 5–15 menit.
- Progress Tracking: Memantau perkembangan dan status pengerjaan tugas.
- Reward & Rank System: Mendapatkan badge setiap menyelesaikan tugas dan meningkatkan rank.
- Focus Timer: Mengatur sesi fokus dengan fitur pause, resume, dan stop.
- Productivity Analytics: Menampilkan statistik waktu fokus, produktivitas, ketepatan waktu, dan pola hambatan.
- Reflection Journal: Menyimpan catatan refleksi pribadi yang dapat dikaitkan dengan tugas.
- User Authentication: Registrasi, login, dan logout dengan pembatasan akses data setiap pengguna.

## Teknologi

| Komponen | Teknologi |
|---|---|
| Bahasa Pemrograman | Python |
| Backend | Django |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| CSS Framework | Bootstrap 5 |
| Data Visualization | Chart.js |
| AI Integration | Google Gemini API |
| Font | Nunito dan Lexend |

## Instalasi dan Menjalankan Aplikasi

### 1. Clone Repository

```bash
git clone https://github.com/fery-sunarto/FirstStep.git
cd FirstStep
```

### 2. Buat Virtual Environment

```bash
python -m venv .venv
```

Aktifkan virtual environment:

Windows:
```bash
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Konfigurasi Environment (`.env`)

File `.env` **tidak ikut di-commit** (sudah ada di `.gitignore`), jadi setiap anggota tim wajib membuatnya sendiri setelah clone. Tanpa langkah ini aplikasi tidak bisa jalan atau tampilannya berantakan.

Salin file contoh menjadi `.env`:

Windows (PowerShell):
```powershell
Copy-Item .env.example .env
```

macOS/Linux:
```bash
cp .env.example .env
```

Lalu buka `.env` dan isi:

| Variabel | Wajib? | Keterangan |
|----------|--------|------------|
| `SECRET_KEY` | **Wajib** | Tanpa ini aplikasi langsung berhenti dengan error `SECRET_KEY belum diisi`. |
| `DEBUG` | **Wajib `True` saat development** | Jika bukan `True`, file CSS, JavaScript, dan gambar tidak dimuat (404) sehingga tampilan web polos. Biarkan `True` di laptop. |
| `ALLOWED_HOSTS` | Opsional | Default `localhost,127.0.0.1` sudah cukup untuk development. |
| `GEMINI_API_KEY` | Opsional | Lihat penjelasan di bawah. |
| `GEMINI_MODEL` | Opsional | Nama model Gemini, ganti di sini tanpa mengubah kode. |

Cara membuat `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Contoh `.env` minimal:

```env
SECRET_KEY=hasil_perintah_di_atas
DEBUG=True
```

API key Gemini dapat diperoleh melalui [Google AI Studio](https://aistudio.google.com/). Integrasi Gemini bersifat opsional: jika `GEMINI_API_KEY` dikosongkan, aplikasi tetap berjalan menggunakan rule-based recommendation system.

> **Tampilan web polos atau tanpa gambar?** Hampir pasti `DEBUG` di `.env` belum `True`. Ubah, simpan, lalu restart `runserver` dan refresh browser dengan Ctrl+Shift+R.

### 5. Migrasi Database

```bash
python manage.py migrate
```

### 6. Jalankan Aplikasi

```bash
python manage.py runserver
```

Buka http://127.0.0.1:8000/ melalui browser.

### 7. Jalankan Pengujian

```bash
python manage.py test
```

## Alur Penggunaan

```text
Daftar / Masuk
      |
  Buat Tugas
      |
 Psychological Check-in
      |
  Rekomendasi Strategi
      |
   Micro-task
      |
  Focus Timer (Opsional)
      |
  Selesaikan Tugas
      |
  Dapatkan Badge
      |
  Tingkatkan Rank
```

## Struktur Proyek

```text
FirstStep/
├── manage.py
├── requirements.txt
├── accounts/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── urls.py
├── tasks/
│   ├── constants.py
│   ├── models.py
│   ├── rules.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── services/
│   │   ├── gemini_client.py
│   │   ├── recommendation.py
│   │   ├── planning.py
│   │   ├── progress.py
│   │   ├── rewards.py
│   │   ├── urgency.py
│   │   └── analytics.py
│   └── tests/
├── templates/
└── static/
    ├── css/
    ├── js/
    └── images/
```

## Arsitektur Sistem

FirstStep menggunakan arsitektur Model-View-Template (MVT) dari Django.

```text
Browser
   |
 urls.py
   |
 views.py
   |
 services/
   |
 models.py
   |
 Database
```

Sistem rekomendasi menggunakan dua lapisan:

1. Rule-based System: Menghasilkan rekomendasi berdasarkan kombinasi hambatan psikologis dan jenis tugas. Dapat berjalan tanpa koneksi internet.
2. Gemini AI: Menyempurnakan rekomendasi agar lebih kontekstual. Jika API gagal atau tidak tersedia, sistem otomatis menggunakan hasil rule-based.

## Konsep Pemrograman

Konsep DDP 1:
- Percabangan dan perulangan.
- Fungsi dan modularisasi.
- List, tuple, dan dictionary.
- Algoritma sederhana untuk prioritas dan rekomendasi.

Konsep tambahan:
- Object-Oriented Programming (OOP).
- Django Model-View-Template (MVT).
- Django ORM dan operasi CRUD.
- Authentication dan authorization.
- Integrasi API eksternal.
- Validasi JSON dan fallback mechanism.
- Database transactions.
- AJAX/fetch dan JSON endpoints.
- Web security dan CSRF protection.
- Automated testing.
- Data visualization menggunakan Chart.js.

## Video Presentasi

(Tambahkan tautan video presentasi di sini.)



**FirstStep — #MulaiAjaDulu 🌱**
