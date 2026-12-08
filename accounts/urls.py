"""URL untuk fitur akun (diawali /accounts/)."""
from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

# Namespace: dipanggil sebagai 'accounts:login', 'accounts:register', dst.
app_name = 'accounts'

urlpatterns = [
    path('register/', views.register, name='register'),
    # Login bawaan Django dengan template milik kita
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='accounts/login.html',
            redirect_authenticated_user=True,
        ),
        name='login',
    ),
    # Logout wajib dipanggil dengan POST (aturan Django)
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
