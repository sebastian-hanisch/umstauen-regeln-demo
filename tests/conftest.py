"""Gemeinsame Fixtures: die Mini-Bucht, an der jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def mini():
    """Das kleinste Gegenbeispiel: 3 Stapel mit je 2 Containern, Höchsthöhe 4, Stapel von unten nach oben (3, 6), (2, 4), (1, 5).

    Handrechnung: blockierend sind 6 (über der 3), 4 (über der 2) und 5 (über der 1), also mindestens 3 Hübe. Das Optimum ist 4:
    5 auf Stapel 2, 5 auf den freien Stapel 3, 4 dazu, 6 auf den freien Stapel 2. Die engste Passung braucht 5."""
    return ((3, 6), (2, 4), (1, 5)), 4
