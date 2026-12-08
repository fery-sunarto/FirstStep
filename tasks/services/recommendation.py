"""Menggabungkan Lapisan 1 (aturan) dan Lapisan 2 (Gemini)."""
import logging

from .. import rules
from ..constants import BARRIER_PRIORITY, SOURCE_AI, SOURCE_RULE
from . import gemini_client

# Logger untuk mencatat kegagalan AI di terminal
logger = logging.getLogger(__name__)


def pick_dominant(barriers):
    """Memilih hambatan dominan berdasarkan urutan prioritas."""
    # Cek dari prioritas tertinggi; yang pertama ditemukan menang
    for barrier in BARRIER_PRIORITY:
        if barrier in barriers:
            return barrier
    raise ValueError('Pilih minimal satu hambatan yang valid.')


def generate_plan(task, barriers):
    """Membuat rencana pengerjaan.

    Return: {"strategy": str, "microtasks": [{"title", "minutes"}], "source": "ai"|"rule"}
    """
    dominant = pick_dominant(barriers)
    # Lapisan 1 selalu dihitung dulu sebagai acuan sekaligus cadangan
    rule_plan = rules.get_plan(dominant, task.task_type)

    try:
        # Lapisan 2: minta Gemini (hasilnya sudah divalidasi di gemini_client)
        ai_plan = gemini_client.generate(task, barriers, rule_plan)
    except Exception as error:  # apa pun kegagalannya, web harus tetap jalan
        logger.warning('Gemini gagal, memakai rule-based: %s', error)
        return {**rule_plan, 'source': SOURCE_RULE}

    return {**ai_plan, 'source': SOURCE_AI}
