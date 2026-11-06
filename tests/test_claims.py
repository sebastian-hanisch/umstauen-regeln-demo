"""JEDE Zahl aus dem README wird hier nachgerechnet (DEMO-PLAYBOOK §4): über dieselben Auswertungsfunktionen wie in der App, über die festen Buchten
0 bis 99 je Zelle, nie über eine einzelne Bucht."""

import json
import statistics
from itertools import permutations

import pytest

import ums_algorithm as A
import ums_constants as C
import ums_evaluation as ev
from ums_scenario import canonical, make_bay, max_height

BANDS = ev.load_bands()


def band(s, h):
    return BANDS[ev.band_key(s, h)]


# Zelle (Stapel, Lagen): Optimum Mittel, engste Passung optimal / % / größte Lücke, niedrigster Stapel optimal / %, Zufall optimal / %
GRID = {
    (3, 2): (1.74, 98, 1, 1, 87, 9, 59, 32),
    (4, 2): (2.25, 100, 0, 0, 68, 19, 47, 46),
    (5, 2): (2.83, 100, 0, 0, 81, 9, 33, 46),
    (3, 3): (5.05, 87, 2, 3, 45, 16, 27, 31),
    (4, 3): (5.81, 91, 2, 2, 39, 20, 9, 51),
    (5, 3): (6.94, 95, 1, 2, 26, 22, 2, 62),
    (3, 4): (8.92, 61, 7, 6, 15, 24, 4, 43),
    (4, 4): (10.44, 52, 7, 4, 3, 32, 0, 58),
    (5, 4): (12.52, 60, 5, 5, 0, 36, 0, 69),
}


@pytest.mark.parametrize("cell", list(GRID))
def test_readme_table_cell(cell):
    opt, t_opt, t_pct, t_max, l_opt, l_pct, r_opt, r_pct = GRID[cell]
    st = band(*cell)
    assert st["n"] == 100
    assert round(st["opt_mean"], 2) == opt
    assert st["tight"]["optimal"] == t_opt and round(st["tight"]["rel_mean"]) == t_pct and st["tight"]["extra_max"] == t_max
    assert st["lowest"]["optimal"] == l_opt and round(st["lowest"]["rel_mean"]) == l_pct
    assert st["random"]["optimal"] == r_opt and round(st["random"]["rel_mean"]) == r_pct


def test_default_cell_absolute_extra_hubs():
    st = band(4, 3)
    assert [round(st[k]["extra_mean"], 2) for k in ("tight", "lowest", "random")] == [0.11, 1.17, 3.01]


def test_the_rule_ranking_holds_in_every_cell():
    for cell in GRID:
        st = band(*cell)
        assert st["tight"]["optimal"] >= st["lowest"]["optimal"] >= st["random"]["optimal"], cell
        assert st["tight"]["rel_mean"] <= st["lowest"]["rel_mean"] <= st["random"]["rel_mean"], cell


def test_tight_fit_drops_with_the_layers_at_every_stack_count():
    for s in C.STACK_CURVE:
        o = [band(s, h)["tight"]["optimal"] for h in C.LAYER_CURVE]
        assert o[0] >= o[1] > o[2], (s, o)
    assert [band(4, h)["tight"]["optimal"] for h in (2, 3, 4)] == [100, 91, 52]


def test_sorted_bays_exist_only_with_two_layers():
    assert [band(s, 2)["zero"] for s in (3, 4, 5)] == [19, 6, 3]
    assert all(band(s, h)["zero"] == 0 for s in (3, 4, 5) for h in (3, 4))


def test_lower_bound_figures():
    assert [band(s, 3)["lb_equal"] for s in (3, 4, 5)] == [19, 20, 25]
    assert [band(s, 4)["lb_equal"] for s in (3, 4, 5)] == [1, 4, 3]
    assert [band(s, 2)["lb_equal"] for s in (3, 4, 5)] == [67, 70, 68]
    assert [round(band(s, 3)["lb_gap_mean"], 2) for s in (3, 4, 5)] == [1.52, 1.28, 1.25]
    assert [round(band(s, 4)["lb_gap_mean"], 2) for s in (3, 4, 5)] == [3.24, 3.00, 3.03]
    assert [round(band(s, 2)["lb_gap_mean"], 2) for s in (3, 4, 5)] == [0.33, 0.30, 0.32]
    assert [band(s, 3)["lb_gap_max"] for s in (3, 4, 5)] == [4, 4, 4]
    assert [band(s, 4)["lb_gap_max"] for s in (3, 4, 5)] == [8, 7, 7]


def test_default_sample_verdict_is_clear():
    rows = ev.sample_rows(4, 3)
    d, se = ev.paired_difference(rows, "lowest", "tight")
    assert round(d, 2) == 1.06 and d / se > 8                      # etwa 8,9 Standardfehler
    assert ev.verdict_sample(rows)[0] == "success"


def test_tie_rule_of_the_lowest_stack_does_not_matter():
    def lowest_reverse(stacks, src, height, c, rng=None):
        return min(A._candidates(stacks, src, height), key=lambda k: (len(stacks[k]), -k))
    for s, h, kleinster, groesster in ((4, 3, 6.98, 7.00), (4, 4, 13.83, 13.73)):
        height = max_height(h)
        a = statistics.mean(A.run_rule(make_bay(s, h, sd), height, A.rule_lowest).moves for sd in range(100))
        r = statistics.mean(A.run_rule(make_bay(s, h, sd), height, lowest_reverse).moves for sd in range(100))
        assert (round(a, 2), round(r, 2)) == (kleinster, groesster), (s, h)


def test_the_smallest_counterexample_numbers():
    bay, h = C.COUNTER_BAY, max_height(2)
    assert (A.solve_exact(bay, h), A.run_rule(bay, h, A.rule_tight_fit).moves, A.blocker_count(bay)) == (4, 5, 3)
    unique, fails = set(), 0
    for perm in permutations(range(1, 7)):
        b = tuple(tuple(perm[i * 2:(i + 1) * 2]) for i in range(3))
        key = canonical(b)
        if key in unique:
            continue
        unique.add(key)
        fails += A.run_rule(b, h, A.rule_tight_fit).moves != A.solve_exact(b, h)
    assert len(unique) == 120 and fails == 1


def test_the_preset_bays_have_the_documented_numbers():
    def numbers(s, l, sd):
        bay, h = make_bay(s, l, sd), max_height(l)
        return A.solve_exact(bay, h), [A.run_rule(bay, h, A.RULES[k], sd).moves for k in C.RULE_KEYS]
    assert numbers(4, 3, C.EVERYDAY_SEED) == (5, [5, 9, 8])
    assert numbers(4, 4, C.TALL_SEED) == (10, [11, 16, 13])
    assert numbers(3, 2, C.COUNTER_SEED) == (4, [5, 5, 5])
    assert numbers(3, 2, C.SORTED_SEED) == (0, [0, 0, 0])


def test_readme_hand_trace_of_the_counterexample():
    ce = ev.counterexample()
    assert [(s.container, s.src + 1, s.dst + 1) for s in ce["tight"].steps] == [(5, 3, 1), (4, 2, 3), (5, 1, 2), (6, 1, 2), (6, 2, 1)]
    assert [(s.container, s.src + 1, s.dst + 1) for s in ce["opt"].steps] == [(5, 3, 2), (5, 2, 3), (4, 2, 3), (6, 1, 2)]


def test_stored_bands_are_valid_json_with_every_cell():
    raw = json.loads(ev.BANDS_FILE.read_text(encoding="utf-8"))
    assert set(raw) == {ev.band_key(s, h) for s in C.STACK_CURVE for h in C.LAYER_CURVE}
