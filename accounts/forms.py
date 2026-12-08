"""Form untuk autentikasi."""
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    """Form daftar akun: username, password, dan konfirmasi password.

    Mewarisi UserCreationForm bawaan Django (inheritance / OOP), sehingga
    validasi dan hashing password sudah ditangani Django.
    """

    class Meta(UserCreationForm.Meta):
        # Hanya username yang diambil dari model User; password sudah disediakan
        fields = ('username',)
