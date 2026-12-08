"""Tes halaman detail: Focus Timer tampil di tugas aktif, tidak di tugas selesai."""
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from tasks.models import Task


@override_settings(GEMINI_API_KEY='')  # tes tidak boleh memanggil AI sungguhan
class FocusTimerPageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('jaka', password='rahasia-123')
        self.client.force_login(self.user)
        self.client.post(reverse('tasks:new'), {'name': 'Makalah', 'task_type': 'MENULIS'})
        self.task = Task.objects.get()
        self.client.post(
            reverse('tasks:checkin', args=[self.task.pk]), {'barriers': ['OVERWHELM']})

    def test_timer_tampil_di_tugas_aktif(self):
        response = self.client.get(reverse('tasks:detail', args=[self.task.pk]))
        self.assertContains(response, 'id="focus-timer"')
        self.assertContains(response, reverse('tasks:focus_record', args=[self.task.pk]))

    def test_timer_tidak_tampil_di_tugas_selesai(self):
        self.task.status = 'selesai'
        self.task.save()
        response = self.client.get(reverse('tasks:detail', args=[self.task.pk]))
        self.assertNotContains(response, 'id="focus-timer"')

    def test_timer_tidak_tampil_sebelum_checkin(self):
        other = Task.objects.create(user=self.user, name='Belum check-in')
        response = self.client.get(reverse('tasks:detail', args=[other.pk]))
        self.assertNotContains(response, 'id="focus-timer"')
