"""Tes pengurutan urgensi dan pencatatan sesi fokus."""
from datetime import timedelta
from types import SimpleNamespace

from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from tasks.models import FocusSession, Task
from tasks.services.urgency import sort_by_urgency


def make(name, delta=None, status='aktif'):
    """Tugas tiruan; delta = timedelta dari sekarang (None = tanpa deadline)."""
    deadline = None if delta is None else timezone.now() + delta
    return SimpleNamespace(name=name, deadline=deadline, status=status)


class UrgencyTests(SimpleTestCase):
    def test_urutan_lengkap(self):
        tasks = [
            make('selesai', -timedelta(days=5), status='selesai'),
            make('tanpa'),
            make('besok', timedelta(days=1, hours=1)),
            make('telat1jam', -timedelta(hours=1, minutes=5)),
            make('nanti sore', timedelta(hours=3, minutes=30)),
            make('telat3hari', -timedelta(days=3, hours=1)),
        ]
        names = [t.name for t in sort_by_urgency(tasks)]
        self.assertEqual(
            names,
            ['telat3hari', 'telat1jam', 'nanti sore', 'besok', 'tanpa', 'selesai'])

    def test_jam_ikut_menentukan_urutan(self):
        # Deadline sama-sama hari ini, tetapi jamnya berbeda
        tasks = [make('lusa jam 20', timedelta(hours=20)),
                 make('jam 2', timedelta(hours=2, minutes=30))]
        self.assertEqual([t.name for t in sort_by_urgency(tasks)], ['jam 2', 'lusa jam 20'])

    def test_label(self):
        result = {t.name: t.urgency_label for t in sort_by_urgency([
            make('a', -timedelta(days=2, hours=1)),
            make('b', -timedelta(hours=3, minutes=30)),
            make('c', timedelta(minutes=45)),
            make('d', timedelta(hours=5, minutes=30)),
            make('e', timedelta(days=4, hours=1)),
            make('f'),
        ])}
        self.assertEqual(result['a'], 'Terlambat 2 hari')
        self.assertEqual(result['b'], 'Terlambat 3 jam')
        self.assertEqual(result['c'], '44 menit lagi')
        self.assertEqual(result['d'], '5 jam lagi')
        self.assertEqual(result['e'], '4 hari lagi')
        self.assertEqual(result['f'], 'Tanpa deadline')


class FocusRecordTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('eka', password='rahasia-123')
        self.client.force_login(self.user)
        self.task = Task.objects.create(user=self.user, name='Tugas fokus')

    def test_sesi_tercatat(self):
        url = reverse('tasks:focus_record', args=[self.task.pk])
        self.client.post(url, {'minutes': 25})
        self.assertEqual(FocusSession.objects.count(), 1)

    def test_durasi_tidak_valid_ditolak(self):
        url = reverse('tasks:focus_record', args=[self.task.pk])
        for bad in ('0', '181', '-5', 'abc', ''):
            self.assertEqual(self.client.post(url, {'minutes': bad}).status_code, 400, bad)
        self.assertEqual(FocusSession.objects.count(), 0)

    def test_durasi_kustom_tercatat(self):
        url = reverse('tasks:focus_record', args=[self.task.pk])
        for minutes in (1, 50, 180):
            self.assertEqual(self.client.post(url, {'minutes': minutes}).status_code, 200)
        self.assertEqual(FocusSession.objects.count(), 3)

    def test_tidak_bisa_catat_ke_tugas_orang_lain(self):
        other = User.objects.create_user('fani', password='rahasia-123')
        task = Task.objects.create(user=other, name='Bukan punyamu')
        url = reverse('tasks:focus_record', args=[task.pk])
        self.assertEqual(self.client.post(url, {'minutes': 5}).status_code, 404)
