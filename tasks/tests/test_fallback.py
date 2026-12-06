"""Tes Gemini: validasi jawaban dan fallback. Tidak memanggil internet."""
import json
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from tasks.services import gemini_client
from tasks.services.recommendation import generate_plan

# Tugas tiruan, cukup berisi atribut yang dibaca service
FAKE_TASK = SimpleNamespace(
    name='Makalah', description='', task_type='MENULIS', deadline=None)


def fake_body(data):
    """Membentuk respons tiruan seperti dari Gemini."""
    return json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps(data)}]}}]})


GOOD = {'strategy': 'Pelan-pelan', 'microtasks': [{'title': 'A', 'minutes': 30}] * 5}


class GeminiTests(SimpleTestCase):
    @override_settings(GEMINI_API_KEY='')
    def test_tanpa_api_key_memakai_aturan(self):
        self.assertEqual(generate_plan(FAKE_TASK, ['OVERWHELM'])['source'], 'rule')

    @override_settings(GEMINI_API_KEY='x')
    @patch('urllib.request.urlopen', side_effect=TimeoutError)
    def test_timeout_memakai_aturan(self, _):
        self.assertEqual(generate_plan(FAKE_TASK, ['OVERWHELM'])['source'], 'rule')

    @patch('tasks.services.gemini_client.generate')
    def test_ai_berhasil(self, mock_generate):
        mock_generate.return_value = gemini_client.parse_response(fake_body(GOOD))
        plan = generate_plan(FAKE_TASK, ['OVERWHELM'])
        self.assertEqual(plan['source'], 'ai')
        self.assertEqual(plan['microtasks'][0]['minutes'], 15)  # dibatasi 15

    def test_jawaban_rusak_ditolak(self):
        bad_bodies = [
            'bukan json',
            '{}',
            fake_body([]),
            fake_body({'strategy': 'x', 'microtasks': []}),
            fake_body({'strategy': 'x', 'microtasks': [{'title': ' ', 'minutes': 5}] * 5}),
        ]
        for body in bad_bodies:
            with self.assertRaises(gemini_client.GeminiError):
                gemini_client.parse_response(body)
