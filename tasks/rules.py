"""Lapisan 1: rekomendasi rule-based (matriks hambatan x jenis tugas).

Lapisan ini selalu jalan, tanpa internet dan tanpa API key.
"""
from copy import deepcopy

from .constants import (
    CODING, DECISION_PARALYSIS, HITUNGAN, LAINNYA, LOW_MOTIVATION, MEMBACA,
    MENULIS, OVERWHELM, PERFECTIONISM, PRESENTASI,
)

# Satu strategi inti untuk tiap hambatan
STRATEGIES = {
    OVERWHELM: 'Pecah tugas jadi langkah kecil, masing-masing maksimal 10 menit. '
               'Cukup lihat satu langkah di depanmu.',
    LOW_MOTIVATION: 'Pakai aturan 5 menit: targetnya super kecil dulu. '
                    'Mulai 5 menit saja, ya.',
    PERFECTIONISM: 'Bikin versi jelek dulu tanpa diedit. '
                   'Hasil yang belum rapi lebih berguna daripada halaman kosong.',
    DECISION_PARALYSIS: 'Putuskan satu langkah pertama sekarang. '
                        'Kalau ragu, pilih acak atau ambil yang paling mudah.',
}

# Template micro-task: tiap item adalah tuple (judul, estimasi menit)
_TEMPLATES = {
    # ----- Task overwhelm -----
    (OVERWHELM, MENULIS): [
        ('Tulis 3 poin utama tulisanmu', 5),
        ('Tulis 1 kalimat untuk tiap poin', 10),
        ('Kembangkan poin pertama jadi 1 paragraf', 10),
        ('Kembangkan poin kedua dan ketiga', 10),
    ],
    (OVERWHELM, CODING): [
        ('Tulis ulang soal dengan bahasamu: input dan output', 5),
        ('Pecah program jadi daftar fungsi kecil', 10),
        ('Buat file dan kerangka fungsi yang masih kosong', 5),
        ('Isi satu fungsi paling sederhana lalu jalankan', 10),
    ],
    (OVERWHELM, MEMBACA): [
        ('Lihat daftar isi, judul, dan subjudul', 5),
        ('Pilih satu bagian pendek dan baca', 10),
        ('Tulis 3 poin dari bagian itu', 5),
        ('Lanjutkan ke satu bagian berikutnya', 10),
    ],
    (OVERWHELM, HITUNGAN): [
        ('Hitung jumlah soal dan tandai yang paling mudah', 5),
        ('Tulis "diketahui" dan "ditanya" untuk soal termudah', 5),
        ('Selesaikan soal termudah itu', 10),
        ('Kerjakan satu soal berikutnya', 10),
    ],
    (OVERWHELM, PRESENTASI): [
        ('Tulis satu kalimat pesan utama presentasi', 5),
        ('Buat daftar judul slide', 10),
        ('Isi poin untuk slide pertama dan kedua', 10),
        ('Isi satu slide inti', 10),
    ],
    (OVERWHELM, LAINNYA): [
        ('Tulis hasil akhir yang diminta dalam satu kalimat', 5),
        ('Buat daftar 3-5 bagian kecil dari tugas', 10),
        ('Siapkan bahan untuk bagian pertama', 5),
        ('Kerjakan bagian pertama saja', 10),
    ],
    # ----- Motivasi lemah -----
    (LOW_MOTIVATION, MENULIS): [
        ('Buka dokumen dan tulis judulnya', 2),
        ('Tulis sembarang tentang topik selama 5 menit', 5),
        ('Pilih satu kalimat bagus lalu lanjutkan', 5),
    ],
    (LOW_MOTIVATION, CODING): [
        ('Buka editor dan buat file tugas', 2),
        ('Tulis komentar berisi tujuan program', 3),
        ('Buat satu baris kode yang bisa dijalankan', 5),
    ],
    (LOW_MOTIVATION, MEMBACA): [
        ('Buka bahan bacaan di halaman pertama', 2),
        ('Baca satu halaman saja', 5),
        ('Tulis satu hal yang baru kamu tahu', 3),
    ],
    (LOW_MOTIVATION, HITUNGAN): [
        ('Buka soal dan siapkan kertas', 2),
        ('Salin satu soal termudah', 3),
        ('Coba kerjakan soal itu selama 5 menit', 5),
    ],
    (LOW_MOTIVATION, PRESENTASI): [
        ('Buat file slide dan tulis judulnya', 2),
        ('Tambahkan 3 slide kosong berjudul', 3),
        ('Isi satu slide dengan 2 poin', 5),
    ],
    (LOW_MOTIVATION, LAINNYA): [
        ('Siapkan alat atau file yang dibutuhkan', 2),
        ('Kerjakan bagian termudah selama 5 menit', 5),
        ('Putuskan: lanjut 5 menit lagi atau istirahat sebentar', 5),
    ],
    # ----- Perfectionism -----
    (PERFECTIONISM, MENULIS): [
        ('Tulis draf kasar tanpa menghapus apa pun', 10),
        ('Lanjutkan draf, jangan edit sampai selesai', 15),
        ('Tandai bagian yang mau diperbaiki', 5),
        ('Perbaiki 3 hal terpenting saja', 10),
    ],
    (PERFECTIONISM, CODING): [
        ('Tulis solusi paling sederhana, boleh belum rapi', 15),
        ('Jalankan dan catat error yang muncul', 5),
        ('Perbaiki satu error terpenting', 10),
        ('Rapikan nama variabel secukupnya', 5),
    ],
    (PERFECTIONISM, MEMBACA): [
        ('Baca cepat tanpa harus paham semuanya', 10),
        ('Tulis ringkasan kasar dari ingatanmu', 5),
        ('Baca ulang hanya bagian yang membingungkan', 10),
    ],
    (PERFECTIONISM, HITUNGAN): [
        ('Coba satu soal, jawaban salah tidak apa-apa', 10),
        ('Cocokkan dengan contoh atau catatan', 5),
        ('Kerjakan soal berikutnya tanpa menghapus coretan', 10),
    ],
    (PERFECTIONISM, PRESENTASI): [
        ('Buat slide polos berisi teks saja', 15),
        ('Latihan ngomong sekali tanpa mengulang', 5),
        ('Perbaiki 2 slide yang paling lemah', 10),
    ],
    (PERFECTIONISM, LAINNYA): [
        ('Tentukan standar "cukup baik" untuk tugas ini', 5),
        ('Buat versi pertama yang kasar', 15),
        ('Perbaiki satu hal terpenting', 10),
    ],
    # ----- Decision paralysis -----
    (DECISION_PARALYSIS, MENULIS): [
        ('Pilih satu subtopik (acak jika ragu)', 3),
        ('Mulai tulis dari bagian termudah', 10),
        ('Tentukan satu bagian berikutnya lalu tulis', 10),
    ],
    (DECISION_PARALYSIS, CODING): [
        ('Pilih satu pendekatan dan abaikan yang lain dulu', 5),
        ('Tulis pseudocode untuk pendekatan itu', 10),
        ('Kodekan langkah pertama dari pseudocode', 10),
    ],
    (DECISION_PARALYSIS, MEMBACA): [
        ('Pilih satu sumber bacaan saja', 3),
        ('Baca bagian yang paling dekat dengan tugas', 10),
        ('Catat satu kutipan atau ide penting', 5),
    ],
    (DECISION_PARALYSIS, HITUNGAN): [
        ('Pilih soal nomor terkecil yang bisa kamu mulai', 2),
        ('Tulis satu rumus yang akan dicoba', 5),
        ('Selesaikan soal dengan rumus itu', 10),
    ],
    (DECISION_PARALYSIS, PRESENTASI): [
        ('Pilih satu template polos dalam 2 menit', 2),
        ('Pilih 3 poin utama dan kunci urutannya', 5),
        ('Buat slide untuk poin pertama', 10),
    ],
    (DECISION_PARALYSIS, LAINNYA): [
        ('Tulis maksimal 3 pilihan langkah pertama', 5),
        ('Pilih satu (lempar koin jika perlu)', 2),
        ('Kerjakan pilihan itu selama 10 menit', 10),
    ],
}

# RULES[(hambatan, jenis_tugas)] -> {"strategy": str, "microtasks": [...]}
# Dibentuk dengan dictionary comprehension dari dua data di atas.
RULES = {
    (barrier, task_type): {
        'strategy': STRATEGIES[barrier],
        'microtasks': [{'title': title, 'minutes': minutes} for title, minutes in steps],
    }
    for (barrier, task_type), steps in _TEMPLATES.items()
}


def get_plan(barrier, task_type):
    """Mengambil rencana untuk satu hambatan dan satu jenis tugas.

    Jika jenis tugas tidak dikenal, dipakai template LAINNYA.
    """
    plan = RULES.get((barrier, task_type)) or RULES[(barrier, LAINNYA)]
    # Kembalikan salinan agar data asli RULES tidak ikut berubah
    return deepcopy(plan)
