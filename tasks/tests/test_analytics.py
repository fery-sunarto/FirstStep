"""Tes statistik analytics."""
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from tasks.models import BarrierCheckin, FocusSession, Task
from tasks.services.analytics import analytics_stats


class AnalyticsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('gita', password='rahasia-123')
        self.task = Task.objects.create(user=self.user, name='Tugas analitik')

    def test_pengguna_baru_tanpa_data(self):
        stats = analytics_stats(self.user)
        self.assertEqual(stats['focus_minutes'], 0)
        self.assertEqual(stats['completion_rate'], 0)
        self.assertIsNone(stats['best_hour_label'])
        self.assertEqual(len(stats['daily']), 7)

    def test_total_menit_fokus(self):
        for minutes in (5, 25):
            FocusSession.objects.create(
                user=self.user, task=self.task, duration_minutes=minutes)
        stats = analytics_stats(self.user)
        self.assertEqual(stats['focus_minutes'], 30)
        self.assertEqual(stats['focus_sessions'], 2)
        self.assertEqual(stats['average_session'], 15)
        self.assertEqual(stats['daily'][-1]['focus_minutes'], 30)  # hari ini

    def test_data_pengguna_lain_tidak_ikut(self):
        other = User.objects.create_user('hana', password='rahasia-123')
        task = Task.objects.create(user=other, name='Punya orang lain')
        FocusSession.objects.create(user=other, task=task, duration_minutes=25)
        self.assertEqual(analytics_stats(self.user)['focus_minutes'], 0)

    def test_hambatan_terhitung(self):
        BarrierCheckin.objects.create(
            task=self.task, barriers=['OVERWHELM', 'LOW_MOTIVATION'],
            dominant_barrier='OVERWHELM')
        counts = {b['code']: b['count'] for b in analytics_stats(self.user)['barriers']}
        self.assertEqual(counts['OVERWHELM'], 1)
        self.assertEqual(counts['PERFECTIONISM'], 0)

    def test_tugas_selesai_tepat_waktu(self):
        Task.objects.create(
            user=self.user, name='Sudah beres', status='selesai',
            deadline=timezone.now() + timedelta(hours=1), completed_at=timezone.now())
        stats = analytics_stats(self.user)
        self.assertEqual(stats['done_tasks'], 1)
        self.assertEqual(stats['on_time'], 1)
        self.assertEqual(stats['completion_rate'], 50)  # 1 dari 2 tugas

    def test_selesai_lewat_jam_deadline_tidak_tepat_waktu(self):
        # Deadline sudah lewat 1 jam saat tugas diselesaikan
        Task.objects.create(
            user=self.user, name='Telat sedikit', status='selesai',
            deadline=timezone.now() - timedelta(hours=1), completed_at=timezone.now())
        stats = analytics_stats(self.user)
        self.assertEqual(stats['with_deadline'], 1)
        self.assertEqual(stats['on_time'], 0)
