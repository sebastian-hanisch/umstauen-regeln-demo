"""Inhalt der App: Kennzahlen der Presets, Schrittregler, Regelwahl, Permalink (AppTest, DEMO-PLAYBOOK §5)."""

import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

import ums_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _run(at=None):
    if at is None:                                              # nicht `at or ...`: ein ungelaufener AppTest ist falsy
        at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def _preset(at, name):
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def test_default_bay_shows_the_everyday_numbers():
    at = _run()
    m = _metrics(at)
    assert m["Hübe: Engste Passung"] == "5" and m["Optimum (bewiesen)"] == "5" and m["Mindestens nötig"] == "4"
    assert any("trifft damit das Optimum (5, bewiesen)" in s.value for s in at.success)


def test_counterexample_preset_shows_a_miss():
    at = _preset(_run(), "Das kleinste Gegenbeispiel")
    m = _metrics(at)
    assert m["Hübe: Engste Passung"] == "5" and m["Optimum (bewiesen)"] == "4" and m["Mindestens nötig"] == "3"
    assert any("1 mehr (25 %)" in w.value for w in at.warning)


def test_sorted_preset_has_no_step_slider_and_says_so():
    at = _preset(_run(), "Schon sortiert")
    assert not [s for s in at.slider if s.label == "Schritt"]
    assert any("schon sortiert" in s.value for s in at.success)
    assert any("keinen Hub" in c.value for c in at.caption)


def test_the_step_slider_walks_through_the_hubs():
    at = _run()
    step = next(s for s in at.slider if s.label == "Schritt")
    assert (step.min, step.max, step.value) == (0, 5, 0)
    assert any(c.value.startswith("Ausgangsbucht") for c in at.caption)
    step.set_value(2).run()
    assert not at.exception
    assert any(c.value.startswith("Hub 2:") for c in at.caption)
    next(s for s in at.slider if s.label == "Schritt").set_value(5).run()
    assert any(c.value.startswith("Hub 5:") and "Danach laufen alle weiteren Abrufe ohne Hub." in c.value for c in at.caption)


def test_changing_the_rule_changes_the_metric_and_keeps_the_comparison():
    at = _run()
    at.sidebar.selectbox(key="rule_select").set_value(1).run()
    assert not at.exception
    m = _metrics(at)
    assert m["Hübe: Niedrigster Stapel"] == "9" and m["Optimum (bewiesen)"] == "5"
    table = next(md.value for md in at.markdown if md.value.startswith("| Regel | Hübe"))
    assert "| Engste Passung | 5 | 0 |" in table and "| Niedrigster Stapel | 9 | 4 |" in table and "| Zufall | 8 | 3 |" in table
    assert "| **Optimum (bewiesen)** | **5** | 0 |" in table and "| Untergrenze (mindestens) | 4 | – |" in table


def test_permalink_is_clamped_to_the_slider_bounds():
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.query_params["stacks"] = "99"
    at.query_params["layers"] = "-4"
    at.query_params["rule"] = "7"
    _run(at)
    assert at.sidebar.slider(key="stacks_slider").value == C.STACKS_MAX
    assert at.sidebar.slider(key="layers_slider").value == C.LAYERS_MIN
    assert at.sidebar.selectbox(key="rule_select").value == 2


def test_the_sample_section_names_the_default_cell_numbers():
    at = _run()
    text = " ".join(md.value for md in at.markdown)
    assert "| Engste Passung | 91 von 100 | 0.11 | 2 | 2 |" in text
    assert "| Niedrigster Stapel | 39 von 100 | 1.17 | 20 | 5 |" in text
    assert "| Zufall | 9 von 100 | 3.01 | 51 | 10 |" in text
    assert any("Das Optimum liegt im Mittel bei 5.81 Hüben." in c.value for c in at.caption)


def test_the_curve_verdict_and_counterexample_verdict_are_present():
    at = _run()
    bodies = [w.value for w in at.warning]
    assert any("100 von 100 Buchten mit 2 Lagen und in 52 von 100 mit 4 Lagen" in b for b in bodies)
    assert any("In der optimalen Folge wird der Container 5 zweimal bewegt" in b for b in bodies)
