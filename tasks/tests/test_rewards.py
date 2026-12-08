"""Tes progress, badge, dan grade (memakai database tes sementara)."""
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase

from tasks.models import MicroTask, Task, TaskBadge
from tasks.services.progress import calculate_percent, toggle_microtask
from tasks.services.rewards import get_grade, get_next_grade


class GradeTests(SimpleTestCase):
    def test_batas_grade(self):
        cases = {0: 'Belum Mulai', 1: 'Pemula', 2: 'Pemula', 3: 'Pejuang',
                 5: 'Jagoan', 10: 'Tangguh', 12: 'Konsisten', 30: 'Master',
                 55: 'Legenda', 75: 'Mitos', 99: 'Mitos'}
        for total, grade in cases.items():
            self.assertEqual(get_grade(total), grade)

    def test_grade_berikutnya(self):
        self.assertEqual(get_next_grade(3)['name'], 'Jagoan')
        self.assertEqual(get_next_grade(3)['remaining'], 2)
        self.assertIsNone(get_next_grade(75))

    def test_persen(self):
        self.assertEqual(calculate_percent(0, 0), 0)
        self.assertEqual(calculate_percent(2, 3), 66)
        self.assertEqual(calculate_percent(3, 3), 100)


class BadgeTests(TestCase):
    def setUp(self):
        # Data awal yang dibuat ulang sebelum setiap tes
        self.user = User.objects.create_user('andi', password='rahasia-123')
        self.task = Task.objects.create(user=self.user, name='Tugas A')
        self.step = MicroTask.objects.create(task=self.task, title='Langkah')

    def test_selesai_memberi_satu_badge(self):
        result = toggle_microtask(self.step.pk, self.user)
        self.assertTrue(result['completed'])
        self.assertTrue(result['grade_up'])
        self.assertEqual(result['grade'], 'Pemula')

    def test_centang_ulang_tidak_menggandakan_badge(self):
        for _ in range(3):  # centang, batal, centang
            result = toggle_microtask(self.step.pk, self.user)
        self.assertFalse(result['completed'])
        self.assertEqual(TaskBadge.objects.count(), 1)

    def test_badge_tetap_ada_setelah_tugas_dihapus(self):
        toggle_microtask(self.step.pk, self.user)
        self.task.delete()
        self.assertEqual(TaskBadge.objects.count(), 1)
