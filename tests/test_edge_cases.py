"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12)."""

import pytest

import ums_algorithm as A
import ums_evaluation as ev


def test_sorted_bay_needs_no_hub():
    bay = ((5, 3), (2, 1), (6, 4))                                     # jeder Container liegt über einem später abzurufenden
    assert A.blocker_count(bay) == 0 and A.solve_exact(bay, 4) == 0
    for rule in A.RULES.values():
        assert A.run_rule(bay, 4, rule).moves == 0


def test_two_stacks_and_one_hub():
    bay = ((1, 2), ())                                                  # die 2 liegt über der 1: ein Hub auf den leeren Stapel
    assert A.solve_exact(bay, 3) == 1 and A.run_rule(bay, 3, A.rule_tight_fit).moves == 1


def test_single_container_and_empty_bay():
    assert A.solve_exact(((1,), ()), 2) == 0
    assert A.solve_exact(((), ()), 2) == 0
    assert A.run_rule(((), ()), 2, A.rule_lowest).steps == ()


def test_exactly_two_containers_in_each_order():
    assert A.solve_exact(((2,), (1,)), 2) == 0
    assert A.solve_exact(((2, 1),), 2) == 0                            # ein Stapel, die 1 oben: kein Hub
    assert A.solve_exact(((1, 2), ()), 2) == 1


def test_a_trace_is_valid_when_only_one_free_slot_remains():
    bay = ((1, 5), (2, 3), (4, 6))                                      # Höchsthöhe 3: jeder Blocker findet genau einen Platz
    tr = A.optimal_trace(bay, 3)
    assert A.check_trace(bay, 3, [(s.container, s.dst) for s in tr.steps]) == A.solve_exact(bay, 3)


def test_ties_between_empty_stacks_are_equivalent():
    a = A.run_rule(((1, 2), (), ()), 3, A.rule_tight_fit)
    assert a.moves == 1 and a.steps[0].dst == 1                         # beide leeren Stapel sind gleichwertig; die Regel nimmt den kleineren Index


def test_extra_percent_has_no_division_by_zero():
    assert ev.extra_percent(0, 0) == 0.0 and ev.extra_percent(3, 0) == 0.0
    assert ev.extra_percent(6, 5) == pytest.approx(20.0)


def test_hubs_grammar():
    assert ev.hubs(1) == "1 Hub" and ev.hubs(0) == "0 Hübe" and ev.hubs(5) == "5 Hübe"
