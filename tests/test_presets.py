"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen; Eigenschaften der Sonderbuchten und der vorberechneten Bänder."""

import pytest

import ums_algorithm as A
import ums_constants as C
import ums_evaluation as ev
import ums_presets as P
from ums_scenario import canonical, make_bay, max_height


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_slider_bounds():
    for preset in C.PRESETS.values():
        assert C.STACKS_MIN <= preset["stacks"] <= C.STACKS_MAX
        assert C.LAYERS_MIN <= preset["layers"] <= C.LAYERS_MAX
        assert 0 <= preset["seed"] <= C.SEED_MAX and preset["rule"] in C.RULE_NAMES


def test_default_preset_equals_the_default_settings():
    first = next(iter(C.PRESETS))
    p = C.PRESETS[first]
    assert ev.Settings(p["stacks"], p["layers"], p["seed"], p["rule"]) == ev.Settings()


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_every_rule_value_has_a_name_and_a_key():
    assert set(C.RULE_NAMES) == set(C.RULE_OF) == set(range(3))
    assert list(C.RULE_OF.values()) == list(C.RULE_KEYS) == list(A.RULES)


def test_the_counterexample_preset_is_the_hand_bay():
    p = C.PRESETS["Das kleinste Gegenbeispiel"]
    bay = make_bay(p["stacks"], p["layers"], p["seed"])
    assert canonical(bay) == canonical(C.COUNTER_BAY)
    a = ev.analyse(ev.Settings(p["stacks"], p["layers"], p["seed"]))
    assert (a.optimum, a.moves("tight"), a.lower) == (4, 5, 3)


def test_the_sorted_preset_needs_no_hub_for_any_rule():
    p = C.PRESETS["Schon sortiert"]
    a = ev.analyse(ev.Settings(p["stacks"], p["layers"], p["seed"]))
    assert a.optimum == 0 and a.lower == 0 and all(a.moves(k) == 0 for k in C.RULE_KEYS)


def test_the_everyday_preset_shows_the_tight_fit_at_the_optimum_and_the_simple_rules_above():
    p = C.PRESETS["Alltag (4 Stapel, 3 Lagen)"]
    a = ev.analyse(ev.Settings(p["stacks"], p["layers"], p["seed"]))
    assert a.moves("tight") == a.optimum and a.moves("lowest") >= a.optimum + 2 and a.moves("random") >= a.optimum + 2


def test_the_tall_preset_shows_a_miss_of_the_tight_fit():
    p = C.PRESETS["Hoch gestapelt (4 Stapel, 4 Lagen)"]
    a = ev.analyse(ev.Settings(p["stacks"], p["layers"], p["seed"]))
    assert a.moves("tight") == a.optimum + 1 and a.moves("lowest") >= a.optimum + 3


@pytest.mark.parametrize("cell", [(3, 2), (4, 3), (3, 4)])
def test_stored_bands_equal_a_fresh_computation(cell):
    stored = ev.load_bands()[ev.band_key(*cell)]
    fresh = ev.cell_stats(ev.sample_rows(*cell))
    assert stored["n"] == fresh["n"] and stored["zero"] == fresh["zero"] and stored["lb_equal"] == fresh["lb_equal"]
    assert stored["opt_mean"] == pytest.approx(fresh["opt_mean"]) and stored["lb_gap_max"] == fresh["lb_gap_max"]
    for k in C.RULE_KEYS:
        for field in ("optimal", "extra_max"):
            assert stored[k][field] == fresh[k][field], (cell, k, field)
        for field in ("extra_mean", "rel_mean"):
            assert stored[k][field] == pytest.approx(fresh[k][field]), (cell, k, field)


def test_sample_rows_use_the_fixed_seeds_and_a_consistent_band():
    rows = ev.sample_rows(3, 2)
    assert [r["seed"] for r in rows] == list(C.SAMPLE_SEEDS)
    for r in rows:
        assert r["lb"] <= r["opt"] <= min(r["tight"], r["lowest"], r["random"])
    st = ev.cell_stats(rows)
    assert 0 <= st["tight"]["optimal"] <= 100 and st["zero"] == sum(r["opt"] == 0 for r in rows)


def test_extra_histogram_counts_every_bay_once():
    rows = ev.sample_rows(4, 3)
    for k in C.RULE_KEYS:
        h = ev.extra_histogram(rows, k)
        assert len(h) == 5 and sum(h) == 100 and h[0] == ev.cell_stats(rows)[k]["optimal"]
    assert ev.extra_histogram([{"opt": 3, "lb": 3, "tight": 9}], "tight") == [0, 0, 0, 0, 1]   # 6 mehr: in „4 oder mehr“


def test_curve_points_follow_the_layer_order():
    pts = ev.curve_points(ev.load_bands(), 4)
    assert [p["layers"] for p in pts] == list(C.LAYER_CURVE) and all(p["n"] == 100 for p in pts)
