"""Szenario: Buchten für das Umstauen. Eine Bucht ist ein Tupel von Stapeln (von unten nach oben) mit den Abrufnummern 1 bis N."""

import random

import ums_constants as C


def make_bay(stacks: int, layers: int, seed: int) -> tuple:
    """Volle Bucht: `stacks` Stapel mit je `layers` Containern, die Abrufnummern 1 bis stacks * layers zufällig verteilt.
    Deterministisch aus (stacks, layers, seed): gleiche Eingabe, gleiche Bucht."""
    n = stacks * layers
    perm = list(range(1, n + 1))
    random.Random(seed).shuffle(perm)
    return tuple(tuple(perm[i * layers:(i + 1) * layers]) for i in range(stacks))


def max_height(layers: int) -> int:
    """Höchsthöhe eines Stapels: Annahme dieser Demo, zwei Lagen mehr als die Anfangsfüllung."""
    return layers + C.EXTRA_LAYERS


def canonical(bay: tuple) -> tuple:
    """Bucht bis auf Vertauschen der Stapel (die Reihenfolge der Stapel spielt für die Kosten keine Rolle)."""
    return tuple(sorted(bay))
