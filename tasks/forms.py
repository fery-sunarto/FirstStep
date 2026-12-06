"""Form dan validasi data dari pengguna (validasi di sisi server)."""
from django import forms
from django.utils import timezone

from .constants import BARRIERS, MIN_TASK_NAME_LENGTH
from .models import JournalEntry, Task


class TaskForm(forms.ModelForm):
    """Form tugas baru. ModelForm membuat field otomatis dari model Task."""

    class Meta:
        model = Task
        fields = ['name', 'description', 'task_type', 'deadline']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Menulis pendahuluan makalah Sosiologi, 300 kata'}),
            'description': forms.Textarea(attrs={
                'rows': 3, 'placeholder': 'Detail tugas (opsional)'}),
            # datetime-local: browser menampilkan pemilih tanggal + jam
            'deadline': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Format yang dikirim input datetime-local (dengan atau tanpa detik)
        self.fields['deadline'].input_formats = ['%Y-%m-%dT%H:%M', '%Y-%m-%dT%H:%M:%S']

    def clean_name(self):
        """Nama tugas minimal 3 karakter (spasi di ujung sudah dibuang Django)."""
        name = self.cleaned_data['name']
        if len(name) < MIN_TASK_NAME_LENGTH:
            raise forms.ValidationError(
                f'Nama tugas minimal {MIN_TASK_NAME_LENGTH} karakter.')
        return name

    def clean_deadline(self):
        """Deadline tidak boleh waktu yang sudah lewat."""
        deadline = self.cleaned_data.get('deadline')
        if deadline and deadline < timezone.now():
            raise forms.ValidationError('Deadline tidak boleh sudah lewat.')
        return deadline


class CheckinForm(forms.Form):
    """Pilihan 1-4 hambatan."""

    barriers = forms.MultipleChoiceField(
        # Pilihan dibentuk dari dictionary BARRIERS
        choices=[(code, info['name']) for code, info in BARRIERS.items()],
        widget=forms.CheckboxSelectMultiple,
        error_messages={'required': 'Pilih minimal satu hambatan, ya.'},
    )


class JournalForm(forms.ModelForm):
    """Form jurnal refleksi."""

    class Meta:
        model = JournalEntry
        fields = ['task', 'content']
        widgets = {'content': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        # Pengguna hanya boleh memilih tugas miliknya sendiri
        self.fields['task'].queryset = Task.objects.filter(user=user)
        self.fields['task'].required = False
