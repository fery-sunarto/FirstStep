"""Statistik untuk halaman analytics (fokus, produktivitas, pola hambatan)."""
from collections import Counter, defaultdict
from datetime import datetime, time, timedelta

from django.db.models import Avg, Count, Sum
from django.utils import timezone

from ..constants import BARRIERS, STATUS_DONE, TASK_TYPES
from ..models import BarrierCheckin, FocusSession, MicroTask, Task

DEFAULT_DAYS = 7  # rentang grafik harian


def _day_list(days):
    """Daftar tanggal (lama -> baru) yang berakhir di hari ini."""
    today = timezone.localdate()
    return [today - timedelta(days=n) for n in range(days - 1, -1, -1)]


def _barrier_counts(user):
    """Berapa kali tiap hambatan dipilih, urut dari yang paling sering."""
    counter = Counter()
    for checkin in BarrierCheckin.objects.filter(task__user=user):
        counter.update(checkin.barriers)
    # Semua hambatan ditampilkan, termasuk yang belum pernah dipilih (0)
    result = [{'code': code, 'count': counter.get(code, 0), **info}
              for code, info in BARRIERS.items()]
    result.sort(key=lambda item: item['count'], reverse=True)
    # 'percent' dipakai template untuk lebar bar; yang terbanyak = 100%
    biggest = result[0]['count'] if result else 0
    for item in result:
        item['percent'] = item['count'] * 100 // biggest if biggest else 0
    return result


def _task_type_counts(user):
    """Jumlah tugas per jenis, memakai annotate (GROUP BY di database)."""
    labels = dict(TASK_TYPES)
    rows = (Task.objects.filter(user=user)
            .order_by()  # kosongkan ordering bawaan model agar GROUP BY benar
            .values('task_type').annotate(total=Count('id')).order_by('-total'))
    return [{'label': labels.get(r['task_type'], r['task_type']), 'total': r['total']}
            for r in rows]


def analytics_stats(user, days=DEFAULT_DAYS):
    """Mengumpulkan semua angka untuk halaman analytics."""
    day_list = _day_list(days)
    # Batas awal rentang grafik, pukul 00:00 waktu lokal
    start = timezone.make_aware(datetime.combine(day_list[0], time.min))

    # ----- Fokus (seluruh waktu) -----
    # aggregate() menghitung total langsung di database
    totals = FocusSession.objects.filter(user=user).aggregate(
        sessions=Count('id'), minutes=Sum('duration_minutes'),
        average=Avg('duration_minutes'))

    # ----- Fokus dan langkah selesai per hari (dalam rentang grafik) -----
    focus_by_day = defaultdict(int)
    hour_counter = Counter()
    recent = FocusSession.objects.filter(user=user, finished_at__gte=start)
    for finished_at, minutes in recent.values_list('finished_at', 'duration_minutes'):
        local = timezone.localtime(finished_at)
        focus_by_day[local.date()] += minutes
        hour_counter[local.hour] += minutes  # jam paling produktif = menit terbanyak

    done_times = MicroTask.objects.filter(
        task__user=user, is_done=True, done_at__gte=start
    ).values_list('done_at', flat=True)
    steps_by_day = Counter(timezone.localtime(t).date() for t in done_times)

    daily = [{
        'date': d,
        'label': d.strftime('%d/%m'),
        'focus_minutes': focus_by_day.get(d, 0),
        'steps_done': steps_by_day.get(d, 0),
    } for d in day_list]

    # ----- Jam paling produktif -----
    best_hour_label = None
    if hour_counter:
        hour = hour_counter.most_common(1)[0][0]
        best_hour_label = f'{hour:02d}.00 - {(hour + 1) % 24:02d}.00'

    # ----- Tugas -----
    tasks = Task.objects.filter(user=user)
    total_tasks = tasks.count()
    done_tasks = tasks.filter(status=STATUS_DONE).count()

    # Ketepatan waktu: tugas selesai yang punya deadline
    finished_with_deadline = list(tasks.filter(
        status=STATUS_DONE, deadline__isnull=False, completed_at__isnull=False))
    # Keduanya datetime, jadi jam ikut diperhitungkan
    on_time = sum(1 for t in finished_with_deadline if t.completed_at <= t.deadline)

    return {
        'days': days,
        'focus_minutes': totals['minutes'] or 0,  # Sum = None jika belum ada data
        'focus_sessions': totals['sessions'],
        'average_session': round(totals['average'] or 0),
        'best_hour_label': best_hour_label,
        'daily': daily,
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
        'completion_rate': done_tasks * 100 // total_tasks if total_tasks else 0,
        'on_time': on_time,
        'with_deadline': len(finished_with_deadline),
        'barriers': _barrier_counts(user),
        'task_types': _task_type_counts(user),
    }
