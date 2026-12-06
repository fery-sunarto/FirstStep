"""View: menerima request, memanggil service, lalu mengirim data ke template.

Semua halaman tugas memakai @login_required dan memfilter berdasarkan
request.user, sehingga pengguna hanya bisa mengakses datanya sendiri.
"""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .constants import BARRIERS, STATUS_DONE
from .forms import CheckinForm, JournalForm, TaskForm
from .models import JournalEntry, MicroTask, Task
from .services import planning, progress


def _get_own_task(request, task_id):
    """Ambil tugas milik user; selain itu tampilkan 404."""
    return get_object_or_404(Task, pk=task_id, user=request.user)


def landing(request):
    """Halaman depan."""
    return render(request, 'landing.html')


@login_required
def dashboard(request):
    """Ringkasan progress, daftar tugas, badge, dan grade."""
    stats = progress.dashboard_stats(request.user)
    return render(request, 'dashboard.html', {'stats': stats})


@login_required
def task_new(request):
    """Membuat tugas baru, lalu lanjut ke check-in hambatan."""
    # request.POST or None: form kosong saat GET, terisi saat POST
    form = TaskForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)  # tahan dulu, pemiliknya belum diisi
        task.user = request.user
        task.save()
        return redirect('tasks:checkin', task_id=task.pk)
    return render(request, 'tasks/form.html', {'form': form})


@login_required
def checkin(request, task_id):
    """Memilih hambatan, lalu sistem membuat rencana."""
    task = _get_own_task(request, task_id)
    if task.status == STATUS_DONE:
        messages.info(request, 'Tugas ini sudah selesai.')
        return redirect('tasks:detail', task_id=task.pk)

    existing = getattr(task, 'checkin', None)  # None jika belum pernah check-in
    selected = existing.barriers if existing else []

    if request.method == 'POST':
        form = CheckinForm(request.POST)
        selected = request.POST.getlist('barriers')
        if form.is_valid():
            planning.create_plan(task, form.cleaned_data['barriers'])
            return redirect('tasks:plan', task_id=task.pk)
    else:
        form = CheckinForm(initial={'barriers': selected})

    return render(request, 'tasks/checkin.html', {
        'task': task,
        'form': form,
        'barriers': BARRIERS,  # data untuk 4 kartu hambatan
        'selected': selected,
    })


@login_required
def plan(request, task_id):
    """Menampilkan rekomendasi (GET) atau membuat ulang dengan AI (POST)."""
    task = _get_own_task(request, task_id)
    # Belum check-in berarti belum ada rencana
    if not hasattr(task, 'checkin'):
        return redirect('tasks:checkin', task_id=task.pk)

    if request.method == 'POST':
        if planning.regenerate_with_ai(task):
            messages.success(request, 'Rencana baru sudah siap.')
        else:
            messages.warning(
                request, 'Belum bisa membuat ulang sekarang. Rencana lama tetap disimpan.')
        # Redirect setelah POST agar refresh tidak mengirim ulang form
        return redirect('tasks:plan', task_id=task.pk)

    return render(request, 'tasks/plan.html', {
        'task': task,
        'checkin': task.checkin,
        'microtasks': task.microtasks.all(),
        'progress': progress.task_progress(task),
    })


@login_required
def detail(request, task_id):
    """Detail tugas: progress bar dan checklist micro-task."""
    task = _get_own_task(request, task_id)
    return render(request, 'tasks/detail.html', {
        'task': task,
        'checkin': getattr(task, 'checkin', None),
        'microtasks': task.microtasks.all(),
        'progress': progress.task_progress(task),
    })


@login_required
@require_POST
def microtask_toggle(request, microtask_id):
    """Endpoint JSON untuk mencentang micro-task (dipanggil lewat fetch)."""
    try:
        result = progress.toggle_microtask(microtask_id, request.user)
    except MicroTask.DoesNotExist as error:
        raise Http404('Micro-task tidak ditemukan.') from error
    return JsonResponse(result)


@login_required
@require_POST
def task_delete(request, task_id):
    """Menghapus tugas. Hanya lewat POST agar tidak terhapus dari klik tautan."""
    _get_own_task(request, task_id).delete()
    messages.success(request, 'Tugas dihapus.')
    return redirect('tasks:dashboard')


@login_required
def journal(request):
    """Daftar dan form jurnal refleksi."""
    form = JournalForm(request.POST or None, user=request.user)
    if request.method == 'POST' and form.is_valid():
        entry = form.save(commit=False)
        entry.user = request.user
        entry.save()
        messages.success(request, 'Catatan tersimpan.')
        return redirect('tasks:journal')
    entries = JournalEntry.objects.filter(user=request.user).select_related('task')
    return render(request, 'journal/list.html', {'form': form, 'entries': entries})
