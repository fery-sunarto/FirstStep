"""Pengurutan tugas berdasarkan kedekatan deadline (urgensi), termasuk jam."""
from django.utils import timezone

from ..constants import STATUS_DONE

# Kode kelompok urgensi. Angka kecil = lebih mendesak, jadi tampil lebih dulu.
OVERDUE = 0      # deadline sudah lewat
UPCOMING = 1     # deadline belum lewat
NO_DEADLINE = 2  # belum punya deadline
FINISHED = 3     # tugas sudah selesai (deadline tidak relevan lagi)


def _describe(seconds):
    """Mengubah selisih detik (positif) menjadi teks singkat: menit, jam, atau hari."""
    if seconds < 3600:
        return f'{max(1, seconds // 60)} menit'
    if seconds < 86400:
        return f'{seconds // 3600} jam'
    return f'{seconds // 86400} hari'


def get_urgency(task, now):
    """Menentukan kelompok dan label urgensi sebuah tugas.

    Return: (kode_kelompok, label_teks)
    """
    # Tugas selesai dicek paling awal agar tidak dianggap "terlambat"
    if task.status == STATUS_DONE:
        return FINISHED, 'Selesai'

    # Tugas tanpa deadline masuk kelompok tersendiri
    if task.deadline is None:
        return NO_DEADLINE, 'Tanpa deadline'

    # Selisih dalam detik: negatif = sudah lewat
    selisih = int((task.deadline - now).total_seconds())

    if selisih < 0:
        return OVERDUE, f'Terlambat {_describe(-selisih)}'
    return UPCOMING, f'{_describe(selisih)} lagi'


def _sort_key(task):
    """Kunci urutan: (kelompok, waktu deadline).

    Hanya kelompok OVERDUE dan UPCOMING yang diurutkan berdasarkan waktu.
    Kelompok lain memakai 0 dan tetap mengikuti urutan awal (terbaru dulu)
    karena sort bersifat stabil.
    """
    if task.urgency_group in (OVERDUE, UPCOMING):
        return (task.urgency_group, task.deadline.timestamp())
    return (task.urgency_group, 0)


def sort_by_urgency(tasks):
    """Mengurutkan tugas dari yang paling mendesak.

    Urutan akhir:
      1. Terlambat (yang paling lama terlambat di atas)
      2. Belum lewat (deadline terdekat di atas)
      3. Tanpa deadline
      4. Selesai
    Tiap tugas diberi atribut urgency_group dan urgency_label untuk template.
    """
    now = timezone.now()
    hasil = list(tasks)  # list() mempertahankan hasil prefetch_related

    for task in hasil:
        task.urgency_group, task.urgency_label = get_urgency(task, now)

    hasil.sort(key=_sort_key)
    return hasil
