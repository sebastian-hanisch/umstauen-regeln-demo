"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

STACKS_MIN, STACKS_MAX, DEFAULT_STACKS = 3, 5, 4          # Zahl der Stapel
LAYERS_MIN, LAYERS_MAX, DEFAULT_LAYERS = 2, 4, 3          # Anfangsfüllung je Stapel (Lagen)
EXTRA_LAYERS = 2                                          # Höchsthöhe = Lagen + 2 (Annahme dieser Demo, nicht aus der Literatur)
SEED_MAX = 999999

RULE_KEYS = ("tight", "lowest", "random")
RULE_NAMES = {0: "Engste Passung", 1: "Niedrigster Stapel", 2: "Zufall"}   # Wert des Reglers -> Name
RULE_OF = {0: "tight", 1: "lowest", 2: "random"}
DEFAULT_RULE = 0

SAMPLE_SEEDS = tuple(range(100))                          # feste Buchten für die Stichprobe: nie eine einzelne Bucht als Befund
SE_FACTOR = 2.0                                           # „klarer Unterschied“: gepaarte Differenz größer als zwei Standardfehler
LAYER_CURVE = (2, 3, 4)                                   # Lagen der vorberechneten Kurve
STACK_CURVE = (3, 4, 5)                                   # Stapelzahlen der vorberechneten Bänder

COLOR_CELL = "#7a8fa6"
COLOR_TARGET = "#2F6B65"       # nächster Abruf
COLOR_MOVED = "#d9822b"        # gerade bewegter Container
COLOR_BLOCK = "#b5545a"        # blockierend (liegt über einem früher abzurufenden)
COLOR_RULE = {"tight": "#2F6B65", "lowest": "#4c78a8", "random": "#a8a29a", "opt": "#222222"}

# Sonderbuchten (Seeds in der Vormessung gefunden, Eigenschaften in tests/test_presets.py festgehalten)
EVERYDAY_SEED = 11     # 4 Stapel x 3 Lagen: Optimum 5, engste Passung 5, niedrigster Stapel 9, Zufall 8
COUNTER_SEED = 6       # 3 x 2: Stapel (3, 6), (2, 4), (1, 5) bis auf Vertauschen der Stapel: das kleinste Gegenbeispiel
TALL_SEED = 9          # 4 x 4: Optimum 10, engste Passung 11, niedrigster Stapel 16, Zufall 13
SORTED_SEED = 0        # 3 x 2: (5, 3), (2, 1), (6, 4): kein einziger Hub
COUNTER_BAY = ((3, 6), (2, 4), (1, 5))

PRESETS = {
    "Alltag (4 Stapel, 3 Lagen)": {"stacks": 4, "layers": 3, "seed": EVERYDAY_SEED, "rule": DEFAULT_RULE},
    "Das kleinste Gegenbeispiel": {"stacks": 3, "layers": 2, "seed": COUNTER_SEED, "rule": DEFAULT_RULE},
    "Hoch gestapelt (4 Stapel, 4 Lagen)": {"stacks": 4, "layers": 4, "seed": TALL_SEED, "rule": DEFAULT_RULE},
    "Schon sortiert": {"stacks": 3, "layers": 2, "seed": SORTED_SEED, "rule": DEFAULT_RULE},
}
PRESET_HELP = {
    "Alltag (4 Stapel, 3 Lagen)": "12 Container: die engste Passung trifft hier das Optimum, niedrigster Stapel und Zufall brauchen mehr Hübe.",
    "Das kleinste Gegenbeispiel": "3 Stapel mit je 2 Containern: die einzige Bucht dieser Größe, an der die engste Passung das Optimum verfehlt.",
    "Hoch gestapelt (4 Stapel, 4 Lagen)": "16 Container: bei vier Lagen verfehlt die engste Passung das Optimum öfter.",
    "Schon sortiert": "Jeder Container liegt über einem später abzurufenden: kein einziger Hub nötig.",
}
