"""Tes matriks rule-based dan pemilihan hambatan dominan."""
from django.test import SimpleTestCase

from tasks import rules
from tasks.constants import BARRIERS, MAX_MINUTES, TASK_TYPES
from tasks.services.recommendation import pick_dominant


class RuleTests(SimpleTestCase):
    def test_semua_kombinasi_tersedia(self):
        # Setiap pasangan hambatan x jenis tugas harus punya rencana yang valid
        for barrier in BARRIERS:
            for task_type, _ in TASK_TYPES:
                plan = rules.RULES[(barrier, task_type)]
                self.assertTrue(plan['strategy'])
                self.assertTrue(3 <= len(plan['microtasks']) <= 8)
                for step in plan['microtasks']:
                    self.assertTrue(1 <= step['minutes'] <= MAX_MINUTES)

    def test_jenis_tidak_dikenal_memakai_lainnya(self):
        self.assertEqual(
            rules.get_plan('OVERWHELM', 'XYZ'), rules.get_plan('OVERWHELM', 'LAINNYA'))

    def test_get_plan_mengembalikan_salinan(self):
        plan = rules.get_plan('OVERWHELM', 'MENULIS')
        plan['microtasks'].clear()
        self.assertTrue(rules.get_plan('OVERWHELM', 'MENULIS')['microtasks'])

    def test_prioritas_hambatan(self):
        self.assertEqual(pick_dominant(['LOW_MOTIVATION', 'OVERWHELM']), 'OVERWHELM')
        self.assertEqual(
            pick_dominant(['PERFECTIONISM', 'DECISION_PARALYSIS']), 'DECISION_PARALYSIS')

    def test_tanpa_hambatan_error(self):
        with self.assertRaises(ValueError):
            pick_dominant([])
