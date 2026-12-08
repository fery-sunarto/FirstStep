"""Mendaftarkan model ke halaman /admin/ agar data mudah diperiksa."""
from django.contrib import admin

from .models import (
    BarrierCheckin, FocusSession, JournalEntry, MicroTask, Task, TaskBadge,
)


class MicroTaskInline(admin.TabularInline):
    """Menampilkan micro-task langsung di halaman tugas."""
    model = MicroTask
    extra = 0  # tidak menampilkan baris kosong tambahan


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'task_type', 'status', 'deadline')
    list_filter = ('status', 'task_type')
    search_fields = ('name',)
    inlines = [MicroTaskInline]


@admin.register(BarrierCheckin)
class BarrierCheckinAdmin(admin.ModelAdmin):
    list_display = ('task', 'dominant_barrier', 'source')


@admin.register(TaskBadge)
class TaskBadgeAdmin(admin.ModelAdmin):
    list_display = ('user', 'task_name', 'earned_at')


@admin.register(FocusSession)
class FocusSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'task', 'duration_minutes', 'finished_at')


# Jurnal cukup memakai tampilan admin standar
admin.site.register(JournalEntry)
