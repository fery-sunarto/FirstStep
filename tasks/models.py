"""Struktur database aplikasi (Django ORM). Tiap class = satu tabel."""
from django.conf import settings
from django.db import models

from .constants import (
    LAINNYA, SOURCE_CHOICES, SOURCE_RULE, STATUS_ACTIVE, STATUS_CHOICES,
    BARRIERS, MAX_TITLE_LENGTH, TASK_TYPES,
)


class Task(models.Model):
    """Satu tugas milik satu pengguna."""

    # CASCADE: jika akun dihapus, tugasnya ikut terhapus
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tasks')
    name = models.CharField('nama tugas', max_length=200)
    description = models.TextField('job desc', blank=True, max_length=2000)
    task_type = models.CharField(
        'jenis tugas', max_length=20, choices=TASK_TYPES, default=LAINNYA)
    # DateTimeField: deadline menyimpan tanggal sekaligus jam
    deadline = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        # Tugas terbaru tampil paling atas
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class BarrierCheckin(models.Model):
    """Hambatan yang dipilih untuk sebuah tugas, beserta strateginya."""

    # OneToOne: satu tugas hanya punya satu check-in
    task = models.OneToOneField(Task, on_delete=models.CASCADE, related_name='checkin')
    barriers = models.JSONField(default=list)  # contoh: ["OVERWHELM", "PERFECTIONISM"]
    dominant_barrier = models.CharField(max_length=30)
    strategy = models.TextField(blank=True)
    source = models.CharField(max_length=4, choices=SOURCE_CHOICES, default=SOURCE_RULE)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def dominant_info(self):
        """Nama, contoh, dan ikon hambatan dominan untuk ditampilkan."""
        return BARRIERS.get(self.dominant_barrier, {})

    def __str__(self):
        return f'{self.task} - {self.dominant_barrier}'


class MicroTask(models.Model):
    """Langkah kecil dari sebuah tugas."""

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='microtasks')
    title = models.CharField(max_length=MAX_TITLE_LENGTH)
    estimated_minutes = models.PositiveSmallIntegerField(default=5)
    order = models.PositiveSmallIntegerField(default=1)
    is_done = models.BooleanField(default=False)
    done_at = models.DateTimeField(null=True, blank=True)
    source = models.CharField(max_length=4, choices=SOURCE_CHOICES, default=SOURCE_RULE)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class TaskBadge(models.Model):
    """Badge yang diraih. 1 tugas selesai = 1 badge."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='badges')
    # SET_NULL: badge tetap tersimpan walaupun tugasnya dihapus
    task = models.OneToOneField(
        Task, on_delete=models.SET_NULL, null=True, blank=True, related_name='badge')
    # Salinan nama tugas agar badge tetap bisa diberi keterangan
    task_name = models.CharField(max_length=200)
    earned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['earned_at']

    def __str__(self):
        return f'Badge {self.user} - {self.task_name}'


class JournalEntry(models.Model):
    """Catatan refleksi (fitur bonus)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='journal_entries')
    task = models.ForeignKey(
        Task, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='journal_entries')
    content = models.TextField('catatan', max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'journal entries'

    def __str__(self):
        return self.content[:40]


class FocusSession(models.Model):
    """Satu sesi fokus yang timernya sudah habis (juga dipakai untuk analytics)."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='focus_sessions')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='focus_sessions')
    # Langkah yang dikerjakan (opsional). SET_NULL: sesi tetap tercatat
    # walaupun langkahnya dihapus saat rencana dibuat ulang.
    microtask = models.ForeignKey(
        MicroTask, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='focus_sessions')
    duration_minutes = models.PositiveSmallIntegerField()  # 5, 15, atau 25
    finished_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Sesi terbaru tampil paling atas
        ordering = ['-finished_at']

    def __str__(self):
        return f'{self.task} - {self.duration_minutes} menit'
