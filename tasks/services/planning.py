"""Menyimpan check-in hambatan dan rencana micro-task ke database."""
from django.db import transaction

from ..constants import SOURCE_RULE, STATUS_ACTIVE
from ..models import BarrierCheckin, MicroTask, Task
from . import recommendation


@transaction.atomic
def save_plan(task, barriers, plan):
    """Menyimpan check-in dan micro-task.

    Micro-task yang sudah dicentang dipertahankan; yang belum dikerjakan diganti.
    """
    task = Task.objects.select_for_update().get(pk=task.pk)
    # Tugas yang sudah selesai tidak boleh diubah rencananya
    if task.status != STATUS_ACTIVE:
        return False

    # Satu tugas punya satu check-in: buat baru atau perbarui
    BarrierCheckin.objects.update_or_create(
        task=task,
        defaults={
            'barriers': barriers,
            'dominant_barrier': recommendation.pick_dominant(barriers),
            'strategy': plan['strategy'],
            'source': plan['source'],
        },
    )

    task.microtasks.filter(is_done=False).delete()
    kept = list(task.microtasks.all())
    # Nomor urut lanjut setelah micro-task yang sudah selesai
    start = max((step.order for step in kept), default=0)
    done_titles = {step.title for step in kept}
    new_steps = [item for item in plan['microtasks'] if item['title'] not in done_titles]
    # Jaga agar selalu ada sisa langkah, supaya tugas tidak macet tanpa pilihan
    if not new_steps:
        new_steps = [{'title': 'Rapikan dan cek ulang hasil tugasmu', 'minutes': 10}]

    MicroTask.objects.bulk_create([
        MicroTask(
            task=task,
            title=item['title'],
            estimated_minutes=item['minutes'],
            order=start + number,
            source=plan['source'],
        )
        for number, item in enumerate(new_steps, start=1)
    ])
    return True


def create_plan(task, barriers):
    """Membuat rencana lalu menyimpannya (dipakai saat check-in)."""
    # AI dipanggil di luar transaksi agar database tidak terkunci selama menunggu
    plan = recommendation.generate_plan(task, barriers)
    save_plan(task, barriers, plan)
    return plan


def regenerate_with_ai(task):
    """Tombol "Buat ulang dengan AI". Rencana lama tidak diubah jika AI gagal."""
    barriers = task.checkin.barriers
    plan = recommendation.generate_plan(task, barriers)
    if plan['source'] == SOURCE_RULE:
        return False
    return save_plan(task, barriers, plan)
