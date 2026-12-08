"""Semua nilai tetap aplikasi dikumpulkan di sini agar mudah diubah.

File ini sengaja tidak mengimpor Django supaya logikanya bisa diuji sendiri.
"""

# ---------- Empat hambatan (barrier) ----------
OVERWHELM = 'OVERWHELM'
LOW_MOTIVATION = 'LOW_MOTIVATION'
PERFECTIONISM = 'PERFECTIONISM'
DECISION_PARALYSIS = 'DECISION_PARALYSIS'

# Dictionary: kode hambatan -> informasi yang ditampilkan di kartu check-in
BARRIERS = {
    OVERWHELM: {
        'name': 'Task Overwhelm',
        'example': 'Tugasnya terlalu besar, bingung mulai dari mana',
        'icon': '🤯',
    },
    LOW_MOTIVATION: {
        'name': 'Motivasi Lemah',
        'example': 'Malas banget, nggak ada dorongan buat mulai',
        'icon': '🪫',
    },
    PERFECTIONISM: {
        'name': 'Perfectionism',
        'example': 'Takut hasilnya jelek, jadi tidak mulai-mulai',
        'icon': '🎯',
    },
    DECISION_PARALYSIS: {
        'name': 'Decision Paralysis',
        'example': 'Terlalu banyak pilihan, bingung memilih langkah',
        'icon': '🔀',
    },
}

# Urutan prioritas: yang paling kiri menang jika pengguna memilih lebih dari satu.
# Hambatan struktural dipecahkan dulu sebelum hambatan emosional.
BARRIER_PRIORITY = [OVERWHELM, DECISION_PARALYSIS, PERFECTIONISM, LOW_MOTIVATION]

# ---------- Jenis tugas ----------
MENULIS = 'MENULIS'
CODING = 'CODING'
MEMBACA = 'MEMBACA'
HITUNGAN = 'HITUNGAN'
PRESENTASI = 'PRESENTASI'
LAINNYA = 'LAINNYA'

# List of tuple (nilai yang disimpan, label yang dilihat pengguna)
TASK_TYPES = [
    (MENULIS, 'Menulis'),
    (CODING, 'Coding'),
    (MEMBACA, 'Membaca'),
    (HITUNGAN, 'Hitungan'),
    (PRESENTASI, 'Presentasi'),
    (LAINNYA, 'Lainnya'),
]

# ---------- Status tugas ----------
STATUS_ACTIVE = 'aktif'
STATUS_DONE = 'selesai'
STATUS_CHOICES = [(STATUS_ACTIVE, 'Aktif'), (STATUS_DONE, 'Selesai')]

# ---------- Sumber micro-task ----------
SOURCE_RULE = 'rule'
SOURCE_AI = 'ai'
SOURCE_CHOICES = [(SOURCE_RULE, 'Aturan'), (SOURCE_AI, 'AI')]

# ---------- Grade ----------
# (jumlah badge minimal, nama grade). HARUS urut dari angka terkecil.
GRADES = [
    (0, 'Belum Mulai'),
    (1, 'Pemula'),
    (3, 'Pejuang'),
    (5, 'Jagoan'),
    (8, 'Tangguh'),
    (12, 'Konsisten'),
    (17, 'Disiplin'),
    (23, 'Ahli'),
    (30, 'Master'),
    (40, 'Grandmaster'),
    (55, 'Legenda'),
    (75, 'Mitos'),
]

# ---------- Batasan ----------
MIN_TASK_NAME_LENGTH = 3
# Jumlah micro-task dari AI yang masih diterima
MIN_MICROTASKS = 3
MAX_MICROTASKS = 8
# Durasi maksimal satu micro-task (menit)
MAX_MINUTES = 15
MAX_TITLE_LENGTH = 200

# ---------- Focus Timer ----------
FOCUS_MIN_MINUTES = 1    # durasi fokus terpendek yang boleh dicatat (menit)
FOCUS_MAX_MINUTES = 180  # durasi fokus terpanjang (menit)
BREAK_MINUTES = 5              # lama istirahat (menit)
