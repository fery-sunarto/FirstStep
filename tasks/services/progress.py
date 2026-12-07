"""Perhitungan progress tugas, statistik dashboard, dan perubahan status."""
from collections import Counter

from django.db import transaction
from django.utils import timezone

from ..constants import BARRIERS, STATUS_ACTIVE, STATUS_DONE
from ..models import BarrierCheckin, MicroTask, Task, TaskBadge
from . import rewards
from .urgency import OVERDUE, sort_by_urgency


def calculate_percent(done, total):
    """Persentase dibulatkan ke bawah, jadi 100 hanya jika benar-benar selesai semua."""
    if total == 0:
        return 0  # hindari pembagian dengan nol
    return done * 100 // total


def task_progress(task):
    """Progress satu tugas dalam persen (0-100)."""
    steps = list(task.microtasks.all())  # memakai hasil prefetch jika ada
    done = sum(1 for step in steps if step.is_done)
    return calculate_percent(done, len(steps))


@transaction.atomic
def toggle_microtask(microtask_id, user):
    """Mencentang/membatalkan satu micro-task lalu memperbarui status tugas.

    @transaction.atomic: semua perubahan berhasil bersama atau batal bersama.
    Raise MicroTask.DoesNotExist jika bukan milik user.
    """
    # Filter task__user memastikan orang lain tidak bisa mengubah data ini
    step = MicroTask.objects.select_related('task').get(pk=microtask_id, task__user=user)
    # Kunci baris tugas agar dua klik bersamaan diproses bergantian
    task = Task.objects.select_for_update().get(pk=step.task_id)
    step.refresh_from_db()

    # Balik status centang
    step.is_done = not step.is_done
    step.done_at = timezone.now() if step.is_done else None
    step.save(update_fields=['is_done', 'done_at'])

    total = task.microtasks.count()
    done = task.microtasks.filter(is_done=True).count()
    percent = calculate_percent(done, total)

    # Nilai default reward jika tidak ada badge baru
    badges = TaskBadge.objects.filter(user=user).count()
    reward = {
        'completed': False,
        'total_badges': badges,
        'grade': rewards.get_grade(badges),
        'previous_grade': rewards.get_grade(badges),
        'grade_up': False,
    }

    if percent == 100:
        task.status = STATUS_DONE
        task.completed_at = task.completed_at or timezone.now()
        reward = rewards.award_badge(task)
    else:
        # Centang dibatalkan: tugas kembali aktif (badge yang sudah diraih tetap ada)
        task.status = STATUS_ACTIVE
        task.completed_at = None
    task.save(update_fields=['status', 'completed_at'])

    return {
        'is_done': step.is_done,
        'progress': percent,
        'done': done,
        'total': total,
        'status': task.status,
        **reward,
    }


def _is_archived(task, now):
    """True jika tugas sudah selesai DAN deadline-nya sudah lewat.

    Tugas seperti ini hanya disembunyikan dari daftar dashboard; datanya tetap
    ada di database (badge, analytics, dan jurnal tidak terpengaruh).
    """
    return (task.status == STATUS_DONE
            and task.deadline is not None
            and task.deadline < now)


def dashboard_stats(user):
    """Mengumpulkan semua angka yang ditampilkan di dashboard."""
    # prefetch_related: ambil semua micro-task sekaligus agar query hemat
    tasks = Task.objects.filter(user=user).prefetch_related('microtasks')
    # Diurutkan dari yang paling mendesak; tiap task mendapat urgency_label
    # dan urgency_group yang bisa dipakai template
    all_items = [{'task': task, 'progress': task_progress(task)}
                 for task in sort_by_urgency(tasks)]
    # Daftar yang ditampilkan: tugas selesai yang deadline-nya sudah lewat disembunyikan
    now = timezone.now()
    items = [i for i in all_items if not _is_archived(i['task'], now)]

    badges = list(TaskBadge.objects.filter(user=user))
    total = len(badges)

    # Hitung hambatan yang paling sering dipilih dengan Counter
    counter = Counter()
    for checkin in BarrierCheckin.objects.filter(task__user=user):
        counter.update(checkin.barriers)
    top_barrier = None
    if counter:
        code, times = counter.most_common(1)[0]
        top_barrier = {'code': code, 'count': times, **BARRIERS.get(code, {})}

    return {
        'tasks': items,
        # Angka ringkasan dihitung dari SEMUA tugas, termasuk yang disembunyikan
        'total_count': len(all_items),
        'active_count': sum(1 for i in all_items if i['task'].status == STATUS_ACTIVE),
        'done_count': sum(1 for i in all_items if i['task'].status == STATUS_DONE),
        # Tugas belum selesai yang deadline-nya sudah lewat (untuk peringatan)
        'overdue_count': sum(1 for i in items if i['task'].urgency_group == OVERDUE),
        'badges': badges,
        'total_badges': total,
        'grade': rewards.get_grade(total),
        'next_grade': rewards.get_next_grade(total),
        'top_barrier': top_barrier,
    }
