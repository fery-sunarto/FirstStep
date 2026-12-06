"""View untuk pendaftaran akun. Login dan logout memakai view bawaan Django."""
from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import RegisterForm


def register(request):
    """Menampilkan form daftar (GET) dan membuat akun baru (POST)."""
    # Pengguna yang sudah login tidak perlu mendaftar lagi
    if request.user.is_authenticated:
        return redirect('tasks:dashboard')

    if request.method == 'POST':
        # Isi form dengan data kiriman pengguna
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()    # simpan akun (password otomatis di-hash)
            login(request, user)  # langsung login setelah daftar
            messages.success(request, 'Akun berhasil dibuat. Yuk, mulai aja dulu!')
            return redirect('tasks:dashboard')
    else:
        form = RegisterForm()  # form kosong untuk kunjungan pertama

    return render(request, 'accounts/register.html', {'form': form})
