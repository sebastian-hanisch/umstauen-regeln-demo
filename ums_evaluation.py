"""Kennzahlen, Verdikt-Logik, Stichprobe über feste Buchten und Bänder. Reine Funktionen: die App ruft st.<Art>(Text), die Tests prüfen jede Zahl."""

import json
from dataclasses import dataclass
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

import ums_algorithm as A
import ums_constants as C
from ums_scenario import make_bay, max_height

BANDS_FILE = Path(__file__).resolve().parent / "ums_bands.json"


@dataclass(frozen=True)
class Settings:
    stacks: int = C.DEFAULT_STACKS
    layers: int = C.DEFAULT_LAYERS
    seed: int = C.EVERYDAY_SEED
    rule: int = C.DEFAULT_RULE


@dataclass(frozen=True)
class Analysis:
    bay: tuple
    height: int
    lower: int          # Untergrenze: blockierende Container
    optimum: int        # bewiesen
    traces: dict        # Regelschlüssel -> Spur
    opt_trace: A.Trace

    def moves(self, key: str) -> int:
        return self.traces[key].moves


def analyse(settings: Settings) -> Analysis:
    bay = make_bay(settings.stacks, settings.layers, settings.seed)
    height = max_height(settings.layers)
    traces = {key: A.run_rule(bay, height, rule, settings.seed) for key, rule in A.RULES.items()}
    opt_trace = A.optimal_trace(bay, height)
    return Analysis(bay, height, A.blocker_count(bay), opt_trace.moves, traces, opt_trace)


def hubs(n: int) -> str:
    return f"{n} Hub" if n == 1 else f"{n} Hübe"


def extra_percent(moves: int, optimum: int) -> float:
    """Mehraufwand gegenüber dem Optimum in Prozent des Optimums; ohne Optimum (0 Hübe) gibt es keinen Prozentwert."""
    return 0.0 if optimum <= 0 else 100.0 * (moves - optimum) / optimum


def comparison(a: Analysis) -> list[dict]:
    """Tabellenzeilen der Kernfrage: Regel, Hübe, Mehr gegen das Optimum."""
    rows = [{"name": C.RULE_NAMES[i], "key": C.RULE_OF[i], "moves": a.moves(C.RULE_OF[i])} for i in range(3)]
    for r in rows:
        r["extra"] = r["moves"] - a.optimum
    return rows


# ---------------------------------------------------------------- Verdikte

def verdict_bay(a: Analysis, rule_index: int) -> tuple[str, str]:
    """Verdikt für die gewählte Regel an der gezeigten Bucht als (Art, Text)."""
    key, name = C.RULE_OF[rule_index], C.RULE_NAMES[rule_index]
    m = a.moves(key)
    if a.optimum == 0:
        return "success", "Die Bucht ist schon sortiert: Es ist kein einziger Hub nötig, das Optimum ist 0."
    if m == a.optimum:
        return "success", f"Die Regel „{name}“ braucht {hubs(m)} und trifft damit das Optimum ({a.optimum}, bewiesen). Mindestens nötig sind {a.lower}."
    return "warning", (f"Die Regel „{name}“ braucht {hubs(m)}, das Optimum ist {a.optimum}: {m - a.optimum} mehr "
                       f"({extra_percent(m, a.optimum):.0f} %). Mindestens nötig sind {a.lower}.")


def moved_often(trace: A.Trace) -> list[tuple[int, int]]:
    """Container, die in der Spur mehr als einmal bewegt werden, als (Container, Zahl der Hübe), aufsteigend nach Nummer."""
    counts: dict[int, int] = {}
    for s in trace.steps:
        counts[s.container] = counts.get(s.container, 0) + 1
    return sorted((c, n) for c, n in counts.items() if n > 1)


def times(n: int) -> str:
    return "zweimal" if n == 2 else f"{n}-mal"


def verdict_counterexample(tight_moves: int, optimum: int, lower: int, often: list[tuple[int, int]]) -> tuple[str, str]:
    """Verdikt des kleinsten Gegenbeispiels; `often` sind die in der optimalen Folge mehrfach bewegten Container mit ihrer Hubzahl."""
    if tight_moves <= optimum:
        return "info", f"An dieser Bucht trifft die engste Passung das Optimum ({optimum} Hübe); sie ist kein Gegenbeispiel."
    extra = ""
    if len(often) == 1:
        c, n = often[0]
        extra = f" In der optimalen Folge wird der Container {c} {times(n)} bewegt."
    elif often:
        extra = " In der optimalen Folge werden mehrere Container mehrfach bewegt: " + ", ".join(f"{c} ({times(n)})" for c, n in often) + "."
    return "warning", (f"Die engste Passung braucht {tight_moves} Hübe, das Optimum ist {optimum} (bewiesen), die Untergrenze liegt bei {lower}."
                       f" Eine Regel, die nur den Zustand jetzt ansieht, erkennt nicht, dass es sich hier lohnt, einen Container ein zweites Mal zu bewegen.{extra}")


def step_lines(trace: A.Trace) -> list[str]:
    """Eine Zeile je Hub in Worten (Stapel ab 1 gezählt)."""
    return [f"Hub {i}: Container {s.container} (über der {s.target}) von Stapel {s.src + 1} auf Stapel {s.dst + 1}" for i, s in enumerate(trace.steps, 1)]


def counterexample() -> dict:
    """Das kleinste Gegenbeispiel (3 Stapel x 2 Lagen): beide Spuren, Untergrenze und die mehrfach bewegten Container der optimalen Folge samt Hubzahl."""
    bay, height = C.COUNTER_BAY, max_height(2)
    tight = A.run_rule(bay, height, A.rule_tight_fit)
    opt = A.optimal_trace(bay, height)
    return {"bay": bay, "height": height, "tight": tight, "opt": opt, "lower": A.blocker_count(bay), "often": moved_often(opt)}


# ---------------------------------------------------------------- Stichprobe und Bänder

def sample_rows(stacks: int, layers: int, seeds=C.SAMPLE_SEEDS) -> list[dict]:
    """Eine Zeile je feste Bucht: Optimum, Untergrenze und Hübe jeder Regel (die Zufallsregel nutzt den Bucht-Seed)."""
    height = max_height(layers)
    rows = []
    for sd in seeds:
        bay = make_bay(stacks, layers, sd)
        row = {"seed": sd, "opt": A.solve_exact(bay, height), "lb": A.blocker_count(bay)}
        for key, rule in A.RULES.items():
            row[key] = A.run_rule(bay, height, rule, sd).moves
        rows.append(row)
    return rows


def cell_stats(rows: list[dict]) -> dict:
    """Kennzahlen einer Stichprobe: Anteil optimaler Buchten, mittlerer Mehraufwand (absolut und relativ), größte Lücke je Regel."""
    n = len(rows)
    stats = {"n": n, "opt_mean": mean(r["opt"] for r in rows), "lb_equal": sum(r["lb"] == r["opt"] for r in rows),
             "lb_gap_mean": mean(r["opt"] - r["lb"] for r in rows), "lb_gap_max": max(r["opt"] - r["lb"] for r in rows),
             "zero": sum(r["opt"] == 0 for r in rows)}
    positive = [r for r in rows if r["opt"] > 0]
    for key in A.RULES:
        stats[key] = {
            "optimal": sum(r[key] == r["opt"] for r in rows),
            "extra_mean": mean(r[key] - r["opt"] for r in rows),
            "extra_max": max(r[key] - r["opt"] for r in rows),
            "rel_mean": mean(100.0 * (r[key] - r["opt"]) / r["opt"] for r in positive) if positive else 0.0,
        }
    return stats


def extra_histogram(rows: list[dict], key: str, cap: int = 4) -> list[int]:
    """Zahl der Buchten mit 0, 1, ..., cap-1 und `cap` oder mehr Hüben über dem Optimum."""
    counts = [0] * (cap + 1)
    for r in rows:
        counts[min(r[key] - r["opt"], cap)] += 1
    return counts


def paired_difference(rows: list[dict], worse: str, better: str) -> tuple[float, float]:
    """Mittel und Standardfehler der gepaarten Differenz (Hübe der Regel `worse` minus Hübe der Regel `better`) über die Buchten."""
    d = [r[worse] - r[better] for r in rows]
    if len(d) < 2:
        return (d[0] if d else 0.0), 0.0
    return mean(d), stdev(d) / sqrt(len(d))


def verdict_sample(rows: list[dict]) -> tuple[str, str]:
    """Verdikt der Stichprobe in drei Zuständen: engste Passung gegen niedrigsten Stapel, „klar“ nur bei mehr als zwei Standardfehlern."""
    st = cell_stats(rows)
    n = st["n"]
    d, se = paired_difference(rows, "lowest", "tight")
    base = (f"In {st['tight']['optimal']} von {n} Buchten trifft die engste Passung das Optimum, der niedrigste Stapel in {st['lowest']['optimal']}, "
            f"der Zufall in {st['random']['optimal']}.")
    if d > C.SE_FACTOR * se:
        return "success", base + f" Die engste Passung braucht im Mittel {d:.2f} Hübe weniger je Bucht als der niedrigste Stapel (klarer Unterschied, mehr als zwei Standardfehler)."
    if d < -C.SE_FACTOR * se:
        return "warning", base + f" Der niedrigste Stapel braucht im Mittel {-d:.2f} Hübe weniger je Bucht als die engste Passung (klarer Unterschied, mehr als zwei Standardfehler)."
    return "info", base + " Zwischen engster Passung und niedrigstem Stapel ist kein klarer Unterschied zu sehen (höchstens zwei Standardfehler)."


def load_bands() -> dict:
    """Vorberechnete Kennzahlen je Zelle (Stapel, Lagen), erzeugt von generate_precomputed.py; Schlüssel „s,h“."""
    return json.loads(BANDS_FILE.read_text(encoding="utf-8"))


def band_key(stacks: int, layers: int) -> str:
    return f"{stacks},{layers}"


def curve_points(bands: dict, stacks: int) -> list[dict]:
    """Anteil optimaler Buchten und mittlerer relativer Mehraufwand je Regel über die Lagen, für eine Stapelzahl."""
    pts = []
    for layers in C.LAYER_CURVE:
        st = bands[band_key(stacks, layers)]
        pts.append({"layers": layers, "n": st["n"], **{k: st[k] for k in A.RULES}, "opt_mean": st["opt_mean"]})
    return pts


def verdict_curve(points: list[dict], stacks: int) -> tuple[str, str]:
    """Verdikt der Lagenkurve: Anteil optimaler Buchten der engsten Passung bei den wenigsten und den meisten Lagen."""
    first, last = points[0], points[-1]
    a, b = first["tight"]["optimal"], last["tight"]["optimal"]
    text = (f"Bei {stacks} Stapeln trifft die engste Passung das Optimum in {a} von {first['n']} Buchten mit {first['layers']} Lagen und in {b} von {last['n']} "
            f"mit {last['layers']} Lagen; im Mittel liegt sie {first['tight']['rel_mean']:.0f} % bzw. {last['tight']['rel_mean']:.0f} % über dem Optimum.")
    if a - b >= 10:
        return "warning", text + " Mit mehr Lagen trifft sie das Optimum deutlich seltener."
    if b - a >= 10:
        return "info", text + " Mit mehr Lagen trifft sie das Optimum öfter."
    return "info", text + " Die Zahl der Lagen ändert hier wenig."
