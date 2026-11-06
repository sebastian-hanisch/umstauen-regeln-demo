"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier."""

import ums_algorithm as A
import ums_constants as C
import ums_evaluation as ev


def _analysis(opt: int, lower: int, tight: int, lowest: int = 0, rnd: int = 0):
    """Analyse mit gesetzten Zahlen: die Spuren tragen nur die Hubzahl (leere Schritte werden mit gleich vielen Platzhaltern gefüllt)."""
    def fake(n):
        return A.Trace(((),), tuple(A.Step(1, 1, 0, 0, ((),)) for _ in range(n)))
    return ev.Analysis(((1,),), 4, lower, opt, {"tight": fake(tight), "lowest": fake(lowest), "random": fake(rnd)}, fake(opt))


def test_bay_verdict_optimum_hit_names_rule_hubs_optimum_and_lower_bound():
    kind, text = ev.verdict_bay(_analysis(5, 4, 5), 0)
    assert kind == "success"
    assert "„Engste Passung“ braucht 5 Hübe" in text and "Optimum (5, bewiesen)" in text and "Mindestens nötig sind 4." in text


def test_bay_verdict_singular_hub_and_other_rules():
    kind, text = ev.verdict_bay(_analysis(1, 1, 0, lowest=1), 1)
    assert kind == "success" and "„Niedrigster Stapel“ braucht 1 Hub " in text
    kind, text = ev.verdict_bay(_analysis(4, 3, 0, rnd=6), 2)
    assert kind == "warning" and "„Zufall“ braucht 6 Hübe" in text and "2 mehr (50 %)" in text


def test_bay_verdict_miss_names_difference_and_percent():
    kind, text = ev.verdict_bay(_analysis(4, 3, 5), 0)
    assert kind == "warning"
    assert "braucht 5 Hübe, das Optimum ist 4: 1 mehr (25 %)" in text and "Mindestens nötig sind 3." in text


def test_bay_verdict_sorted_bay():
    kind, text = ev.verdict_bay(_analysis(0, 0, 0, lowest=0, rnd=0), 0)
    assert kind == "success" and "schon sortiert" in text and "Optimum ist 0" in text


def _row(opt, tight, lowest, rnd=0, lb=0):
    return {"opt": opt, "lb": lb, "tight": tight, "lowest": lowest, "random": rnd}


def test_sample_verdict_clear_difference_in_favour_of_the_tight_fit():
    rows = [_row(5, 5, 7), _row(5, 6, 8), _row(4, 4, 7), _row(6, 6, 8)]           # Differenz 2, 2, 3, 2: Mittel 2,25, Standardfehler 0,25
    kind, text = ev.verdict_sample(rows)
    assert kind == "success"
    assert "In 3 von 4 Buchten trifft die engste Passung das Optimum, der niedrigste Stapel in 0, der Zufall in 0." in text
    assert "im Mittel 2.25 Hübe weniger je Bucht als der niedrigste Stapel" in text and "mehr als zwei Standardfehler" in text


def test_sample_verdict_clear_difference_against_the_tight_fit():
    rows = [_row(5, 8, 5), _row(5, 7, 5), _row(4, 7, 4), _row(6, 8, 6)]
    kind, text = ev.verdict_sample(rows)
    assert kind == "warning" and "Der niedrigste Stapel braucht im Mittel 2.50 Hübe weniger" in text


def test_sample_verdict_no_clear_difference_at_exactly_two_standard_errors_or_less():
    rows = [_row(5, 5, 6), _row(5, 7, 5), _row(4, 4, 5), _row(6, 6, 6)]           # Differenz 1, -2, 1, 0: Mittel 0, kein Unterschied
    kind, text = ev.verdict_sample(rows)
    assert kind == "info" and "kein klarer Unterschied" in text


def test_sample_verdict_threshold_is_two_standard_errors():
    # Differenzen 1, 1, 1, 1, 1, 1, 1, 1, 1, 0: Mittel 0,9, Standardabweichung 0,3162, SE 0,1 -> 9 SE: klar
    rows = [_row(5, 5, 6)] * 9 + [_row(5, 5, 5)]
    assert ev.verdict_sample(rows)[0] == "success"
    # Differenzen 2, 0, 0, 0 ...: Mittel 0,5, SD 1, SE 0,5 -> genau ein SE: kein klarer Unterschied
    rows = [_row(5, 5, 7), _row(5, 5, 5), _row(5, 5, 5), _row(5, 5, 5)]
    assert ev.verdict_sample(rows)[0] == "info"


def test_paired_difference_by_hand():
    rows = [_row(5, 5, 7), _row(5, 5, 5), _row(5, 5, 5), _row(5, 5, 5)]
    d, se = ev.paired_difference(rows, "lowest", "tight")
    assert d == 0.5 and abs(se - 0.5) < 1e-12
    assert ev.paired_difference([_row(1, 1, 3)], "lowest", "tight") == (2, 0.0)
    assert ev.paired_difference([], "lowest", "tight") == (0.0, 0.0)


def test_curve_verdict_three_cases_and_names_numbers():
    def pts(a, b):
        return [{"layers": 2, "n": 100, "tight": {"optimal": a, "rel_mean": 1.0}},
                {"layers": 4, "n": 100, "tight": {"optimal": b, "rel_mean": 7.0}}]
    kind, text = ev.verdict_curve(pts(98, 61), 3)
    assert kind == "warning"
    assert "Bei 3 Stapeln trifft die engste Passung das Optimum in 98 von 100 Buchten mit 2 Lagen und in 61 von 100 mit 4 Lagen" in text
    assert "im Mittel liegt sie 1 % bzw. 7 % über dem Optimum" in text and "deutlich seltener" in text
    assert ev.verdict_curve(pts(90, 80), 3)[0] == "warning"          # genau 10 Punkte Unterschied zählen noch als deutlich
    assert ev.verdict_curve(pts(90, 81), 3)[0] == "info" and "wenig" in ev.verdict_curve(pts(90, 81), 3)[1]
    kind, text = ev.verdict_curve(pts(50, 70), 3)
    assert kind == "info" and "öfter" in text


def test_counterexample_verdict():
    kind, text = ev.verdict_counterexample(5, 4, 3, [(5, 2)])
    assert kind == "warning"
    assert "braucht 5 Hübe, das Optimum ist 4 (bewiesen), die Untergrenze liegt bei 3." in text
    assert "wird der Container 5 zweimal bewegt" in text
    assert "3-mal" in ev.verdict_counterexample(5, 4, 3, [(5, 3)])[1]
    assert "mehrere Container mehrfach bewegt: 2 (zweimal), 7 (3-mal)" in ev.verdict_counterexample(5, 4, 3, [(2, 2), (7, 3)])[1]
    kind, text = ev.verdict_counterexample(4, 4, 3, [])
    assert kind == "info" and "kein Gegenbeispiel" in text
    assert "mehrfach" not in ev.verdict_counterexample(5, 4, 3, [])[1]


def test_the_real_counterexample_matches_the_verdict_numbers():
    ce = ev.counterexample()
    assert (ce["tight"].moves, ce["opt"].moves, ce["lower"], ce["often"]) == (5, 4, 3, [(5, 2)])
    assert ev.moved_often(ce["tight"]) == [(5, 2), (6, 2)]                        # die engste Passung bewegt 5 und 6 je zweimal
    assert ev.step_lines(ce["opt"])[0] == "Hub 1: Container 5 (über der 1) von Stapel 3 auf Stapel 2"
    assert C.COUNTER_BAY == ce["bay"]
