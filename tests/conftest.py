"""Gemeinsame Fixtures: das Beispiel A (x -> 11 x mod 31), an dem jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/orakel_hilfe.py


@pytest.fixture
def beispiel_a():
    """Das Gitter y = 11 x mod 31: gegebene Basis (1, 11), (0, 31); reduziert (-3, -2), (-5, 7) nach 2 Schritten (Quotienten 3 und -2), Längen² 13 und 74."""
    return 11, 31
