"""Kern gegen Handrechnung, unabhängigen Prüfer und Eigenschaften (DEMO-PLAYBOOK §1b und §12)."""

import random

import pytest

import ums_algorithm as A
from ums_scenario import canonical, make_bay, max_height


def _moves(trace):
    return [(s.container, s.dst) for s in trace.steps]


def test_autopop_takes_what_is_on_top_and_due(mini):
    bay, _ = mini
    st, popped = A.autopop(bay)
    assert popped == [] and st == bay                                # die 1 liegt unter der 5: nichts ist dran und erreichbar
    st2, popped2 = A.autopop(((2, 1), (3,)))
    assert popped2 == [1, 2, 3] and st2 == ((), ())                  # nach der 1 liegt die 2 oben, danach die 3


def test_blocker_count_by_hand(mini):
    bay, _ = mini
    assert A.blocker_count(bay) == 3
    assert A.stack_blockers((1, 2, 3)) == 2                          # 2 und 3 liegen über der 1
    assert A.stack_blockers((3, 2, 1)) == 0                          # absteigend von unten nach oben: nichts blockiert
    assert A.stack_blockers((2, 5, 3, 1)) == 2                       # 5 über der 2, 3 über der 2; die 1 blockiert nichts


def test_hand_calculation_on_the_mini_bay(mini):
    bay, h = mini
    assert A.solve_exact(bay, h) == 4
    assert A.run_rule(bay, h, A.rule_tight_fit).moves == 5
    opt = A.optimal_trace(bay, h)
    assert opt.moves == 4 and _moves(opt) == [(5, 1), (5, 2), (4, 2), (6, 1)]   # Ziele 0-basiert: 5 auf Stapel 2, 5 auf Stapel 3, 4 auf Stapel 3, 6 auf Stapel 2
    assert A.check_trace(bay, h, _moves(opt)) == 4


def test_tight_fit_hand_trace(mini):
    bay, h = mini
    tr = A.run_rule(bay, h, A.rule_tight_fit)
    assert _moves(tr) == [(5, 0), (4, 2), (5, 1), (6, 1), (6, 0)]
    assert A.check_trace(bay, h, _moves(tr)) == 5


def test_rules_choose_as_described():
    # Blocker 3 kommt von Stapel 1 (Index 0); die übergebene Bucht ist die nach dem Herausnehmen
    assert A.rule_tight_fit(((7,), (5, 8), (9,), ()), 0, 6, 3) == 1   # engste Passung: kleinster Wert über 3 ist 5 (Stapel 2)
    assert A.rule_tight_fit(((7,), (2, 8), (9,), ()), 0, 6, 3) == 2   # Stapel 2 blockiert (2 < 3); unter 9 und leer ist 9 enger
    assert A.rule_tight_fit(((7,), (2, 8), (1,), (4,)), 0, 6, 9) == 3 # alle blockieren: größter frühester Abruf ist 4 (Stapel 4)
    assert A.rule_lowest(((7,), (5, 8), (9,), ()), 0, 6, 3) == 3       # leerer Stapel zuerst
    assert A.rule_lowest(((4, 5), (1,), (2,)), 0, 6, 3) == 1           # Gleichstand der Höhe: kleinerer Index


def test_full_stacks_are_not_candidates():
    stacks = ((1, 2), (3, 4), (5,))                                    # Höchsthöhe 2: nur Stapel 3 hat Platz (Quelle ist Stapel 1)
    for rule in (A.rule_tight_fit, A.rule_lowest):
        assert rule(stacks, 0, 2, 9) == 2
    assert A.rule_random(stacks, 0, 2, 9, random.Random(1)) == 2


def test_every_rule_produces_a_valid_trace_on_random_bays():
    for sd in range(60):
        s, l = 3 + sd % 3, 2 + sd % 3
        bay, h = make_bay(s, l, sd), max_height(l)
        for key, rule in A.RULES.items():
            tr = A.run_rule(bay, h, rule, sd)
            assert A.check_trace(bay, h, _moves(tr)) == tr.moves, (sd, key)


def test_optimal_trace_is_valid_and_has_the_optimum_length():
    for sd in range(40):
        bay, h = make_bay(4, 3, sd), max_height(3)
        tr = A.optimal_trace(bay, h)
        assert tr.moves == A.solve_exact(bay, h) and A.check_trace(bay, h, _moves(tr)) == tr.moves, sd


def test_lower_bound_never_exceeds_the_optimum_and_rules_never_beat_it():
    for sd in range(60):
        bay, h = make_bay(4, 3, sd), max_height(3)
        opt = A.solve_exact(bay, h)
        assert A.blocker_count(bay) <= opt, sd
        assert all(A.run_rule(bay, h, r, sd).moves >= opt for r in A.RULES.values()), sd


def test_optimum_and_tight_fit_do_not_depend_on_the_order_of_the_stacks():
    rng = random.Random(3)
    for sd in range(30):
        bay, h = make_bay(4, 3, sd), max_height(3)
        shuffled = list(bay)
        rng.shuffle(shuffled)
        shuffled = tuple(shuffled)
        assert A.solve_exact(shuffled, h) == A.solve_exact(bay, h), sd
        assert A.run_rule(shuffled, h, A.rule_tight_fit).moves == A.run_rule(bay, h, A.rule_tight_fit).moves, sd


def test_check_trace_rejects_rule_violations(mini):
    bay, h = mini
    with pytest.raises(ValueError):
        A.check_trace(bay, h, [(6, 1)])                                # 6 liegt nicht oben auf dem Stapel des Ziels (dort liegt die 5 oben)
    with pytest.raises(ValueError):
        A.check_trace(bay, h, [(5, 2)])                                # Ziel der 5 ist der eigene Stapel
    with pytest.raises(ValueError):
        A.check_trace(bay, h, [(5, 7)])                                # Stapel gibt es nicht
    with pytest.raises(ValueError):
        A.check_trace(bay, h, [])                                      # Bucht danach nicht leer
    full = ((2, 3), (4, 5), (1, 6))                                    # Höchsthöhe 2: Stapel 1 ist voll
    with pytest.raises(ValueError):
        A.check_trace(full, 2, [(6, 0)])


def test_make_bay_is_deterministic_and_a_permutation():
    assert make_bay(4, 3, 11) == make_bay(4, 3, 11)
    assert make_bay(4, 3, 11) != make_bay(4, 3, 12)
    assert sorted(c for s in make_bay(5, 4, 7) for c in s) == list(range(1, 21))
    assert canonical(((3, 6), (2, 4), (1, 5))) == canonical(((1, 5), (3, 6), (2, 4)))
