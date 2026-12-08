"""URL aplikasi utama."""
from django.urls import path

from . import views

# Namespace: dipanggil sebagai 'tasks:dashboard', 'tasks:detail', dst.
app_name = 'tasks'

urlpatterns = [
    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('analytics/', views.analytics, name='analytics'),
    path('tasks/new/', views.task_new, name='new'),
    # <int:task_id> menangkap angka dari URL dan mengirimnya ke view
    path('tasks/<int:task_id>/', views.detail, name='detail'),
    path('tasks/<int:task_id>/checkin/', views.checkin, name='checkin'),
    path('tasks/<int:task_id>/plan/', views.plan, name='plan'),
    path('tasks/<int:task_id>/delete/', views.task_delete, name='delete'),
    path('tasks/<int:task_id>/focus/', views.focus_record, name='focus_record'),
    path('api/microtasks/<int:microtask_id>/toggle/',
         views.microtask_toggle, name='toggle'),
    path('journal/', views.journal, name='journal'),
]
