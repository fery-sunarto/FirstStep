"""Tes alur dari awal sampai akhir dan keamanan akses."""
from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from tasks.models import Task


@override_settings(GEMINI_API_KEY='')  # tes tidak boleh memanggil AI sungguhan
class FlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('budi', password='rahasia-123')
        self.client.force_login(self.user)

    def test_alur_lengkap(self):
        # 1. Buat tugas
        self.client.post(reverse('tasks:new'), {'name': 'Makalah', 'task_type': 'MENULIS'})
        task = Task.objects.get()
        # 2. Check-in hambatan
        response = self.client.post(
            reverse('tasks:checkin', args=[task.pk]), {'barriers': ['OVERWHELM']})
        self.assertRedirects(response, reverse('tasks:plan', args=[task.pk]))
        # 3. Centang semua micro-task
        for step in task.microtasks.all():
            data = self.client.post(reverse('tasks:toggle', args=[step.pk])).json()
        self.assertEqual(data['progress'], 100)
        self.assertTrue(data['completed'])
        # 4. Semua halaman bisa dibuka
        for url in [reverse('tasks:landing'), reverse('tasks:dashboard'),
                    reverse('tasks:new'), reverse('tasks:journal'),
                    reverse('tasks:detail', args=[task.pk]),
                    reverse('tasks:plan', args=[task.pk])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_nama_terlalu_pendek_ditolak(self):
        self.client.post(reverse('tasks:new'), {'name': 'ab', 'task_type': 'MENULIS'})
        self.assertFalse(Task.objects.exists())

    def test_tidak_bisa_akses_tugas_orang_lain(self):
        other = User.objects.create_user('cici', password='rahasia-123')
        task = Task.objects.create(user=other, name='Rahasia')
        step = task.microtasks.create(title='x')
        self.assertEqual(
            self.client.get(reverse('tasks:detail', args=[task.pk])).status_code, 404)
        self.assertEqual(
            self.client.post(reverse('tasks:toggle', args=[step.pk])).status_code, 404)
        self.assertEqual(
            self.client.post(reverse('tasks:delete', args=[task.pk])).status_code, 404)

    def test_halaman_auth(self):
        self.client.logout()
        for name in ['accounts:login', 'accounts:register']:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        response = self.client.post(reverse('accounts:register'), {
            'username': 'dodi', 'password1': 'Kuat-sekali-928', 'password2': 'Kuat-sekali-928'})
        self.assertRedirects(response, reverse('tasks:dashboard'))
