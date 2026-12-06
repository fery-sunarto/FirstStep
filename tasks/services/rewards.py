"""Sistem reward: 1 tugas selesai = 1 badge; jumlah badge menentukan grade."""
from ..constants import GRADES
from ..models import TaskBadge


def get_grade(total_badges):
    """Mengembalikan nama grade sesuai jumlah badge."""
    grade = GRADES[0][1]
    # Naik terus selama jumlah badge masih memenuhi batas
    for minimum, name in GRADES:
        if total_badges >= minimum:
            grade = name
    return grade


def get_next_grade(total_badges):
    """Info grade berikutnya, atau None jika sudah grade tertinggi."""
    previous_minimum = 0
    for minimum, name in GRADES:
        if total_badges < minimum:
            # Persentase perjalanan dari batas grade sekarang ke batas berikutnya
            percent = (total_badges - previous_minimum) * 100 // (minimum - previous_minimum)
            return {'name': name, 'remaining': minimum - total_badges, 'percent': percent}
        previous_minimum = minimum
    return None


def award_badge(task):
    """Memberi badge untuk tugas yang selesai (maksimal satu per tugas).

    Return: dict berisi completed, total_badges, grade, previous_grade, grade_up.
    "completed" bernilai True hanya jika badge BARU dibuat.
    """
    # get_or_create mencegah badge ganda jika tugas dicentang ulang
    _, created = TaskBadge.objects.get_or_create(
        task=task,
        defaults={'user': task.user, 'task_name': task.name},
    )
    total = TaskBadge.objects.filter(user=task.user).count()
    grade = get_grade(total)
    # Grade sebelum badge ini didapat
    previous = get_grade(total - 1) if created else grade
    return {
        'completed': created,
        'total_badges': total,
        'grade': grade,
        'previous_grade': previous,
        'grade_up': grade != previous,
    }
