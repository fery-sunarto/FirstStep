"""Daftar URL tingkat proyek. Detail tiap fitur ada di urls.py masing-masing app."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Halaman admin bawaan Django
    path('admin/', admin.site.urls),
    # Daftar, login, logout
    path('accounts/', include('accounts.urls')),
    # Semua halaman utama (landing, dashboard, tugas, jurnal)
    path('', include('tasks.urls')),
]
