"""Orakel-Test umstauen-regeln-demo: Kern gegen einen ANDEREN Rechenweg (ORACLE-PLAYBOOK, DEMO-PLAYBOOK §12).

Orakel 1: Breitensuche über alle Buchtzustände (ungeordnete Stapel, kein Symmetriebruch, keine Untergrenze, kein Budget). Jede Kante ist ein Hub mit den
folgenden kostenlosen Abrufen; die erste Tiefe, in der ein leerer Zustand auftaucht, ist das Optimum. Der Kern rechnet dagegen mit Tiefensuche, iterativer
Vertiefung, Untergrenze und Zustandsmerken. Orakel 2: Aufzählung aller Wahlfolgen mit Abbruchtiefe (kein Memo, keine Untergrenze), nur mit der Lösung der
engsten Passung als obere Schranke. Das Orakel wurde vorher am Handbeispiel geprüft (Optimum 4 für ((3, 6), (2, 4), (1, 5)), von Hand nachvollzogen).
Der große Lauf (200 Buchten je Zelle, 5 Zellen, 0 Abweichungen) steht im Planungsordner der Linie (vormessung/run_um_0.log); hier laufen kleinere Mengen."""

import ums_algorithm as A
from ums_scenario import canonical, make_bay, max_height


def _pop(st):
    """Eigene Fassung des kostenlosen Abrufs auf Listen (nicht aus dem Kern)."""
    st = [list(s) for s in st]
    while True:
        items = [c for s in st for c in s]
        if not items:
            return st
        t = min(items)
        hit = [s for s in st if s and s[-1] == t]
        if not hit:
            return st
        hit[0].pop()


def bfs_optimum(bay, height):
    """Kleinste Zahl Hübe per Breitensuche über Zustände (Tupel von Tupeln, Stapelreihenfolge bleibt)."""
    start = tuple(tuple(s) for s in _pop(bay))
    if not any(start):
        return 0
    frontier, seen, depth = {start}, {start}, 0
    while frontier:
        depth += 1
        nxt = set()
        for state in frontier:
            items = [c for s in state for c in s]
            t = min(items)
            src = next(i for i, s in enumerate(state) if t in s)
            c = state[src][-1]
            for dst in range(len(state)):
                if dst == src or len(state[dst]) >= height:
                    continue
                st = [list(s) for s in state]
                st[src].pop()
                st[dst].append(c)
                new = tuple(tuple(s) for s in _pop(st))
                if not any(new):
                    return depth
                if new not in seen:
                    seen.add(new)
                    nxt.add(new)
        frontier = nxt
    raise AssertionError("keine Lösung")


def enumerate_optimum(bay, height, cap):
    """Kleinste Kosten unter `cap` durch Aufzählung aller Wahlfolgen (kein Memo); gibt cap zurück, wenn nichts darunter liegt."""
    st = _pop(bay)
    if not any(st):
        return 0
    if cap <= 1:
        return cap
    items = [c for s in st for c in s]
    t = min(items)
    src = next(i for i, s in enumerate(st) if t in s)
    c = st[src][-1]
    best = cap
    for dst in range(len(st)):
        if dst == src or len(st[dst]) >= height:
            continue
        nxt = [list(s) for s in st]
        nxt[src].pop()
        nxt[dst].append(c)
        best = min(best, 1 + enumerate_optimum(nxt, height, best - 1))
    return best


def count_optimal_sequences(bay, height, budget):
    """Zahl der verschiedenen Hubfolgen (Container, Zielstapel) mit genau `budget` Hüben, die die Bucht leeren."""
    st = _pop(bay)
    if not any(st):
        return 1 if budget == 0 else 0
    if budget == 0:
        return 0
    items = [c for s in st for c in s]
    t = min(items)
    src = next(i for i, s in enumerate(st) if t in s)
    c = st[src][-1]
    total = 0
    for dst in range(len(st)):
        if dst == src or len(st[dst]) >= height:
            continue
        nxt = [list(s) for s in st]
        nxt[src].pop()
        nxt[dst].append(c)
        total += count_optimal_sequences(nxt, height, budget - 1)
    return total


def test_oracle_on_the_hand_bay(mini):
    bay, h = mini
    assert bfs_optimum(bay, h) == 4 and A.solve_exact(bay, h) == 4
    assert enumerate_optimum(bay, h, 6) == 4


def test_the_hand_bay_has_exactly_one_optimal_sequence(mini):
    bay, h = mini
    assert count_optimal_sequences(bay, h, 3) == 0
    assert count_optimal_sequences(bay, h, 4) == 1


def test_exact_solver_matches_breadth_first_search_on_small_bays():
    for stacks, layers, seeds in ((3, 2, 120), (4, 2, 80), (3, 3, 80)):
        h = max_height(layers)
        for sd in range(seeds):
            bay = make_bay(stacks, layers, sd)
            assert A.solve_exact(bay, h) == bfs_optimum(bay, h), (stacks, layers, sd)


def test_exact_solver_matches_the_enumeration_on_twelve_containers():
    for stacks, layers in ((4, 3), (3, 4)):
        h = max_height(layers)
        for sd in range(25):
            bay = make_bay(stacks, layers, sd)
            ub = A.run_rule(bay, h, A.rule_tight_fit).moves
            assert A.solve_exact(bay, h) == enumerate_optimum(bay, h, ub), (stacks, layers, sd)


def test_the_counterexample_is_the_only_failure_of_the_tight_fit_among_all_3x2_bays():
    from itertools import permutations
    h = max_height(2)
    unique, fails = set(), set()
    for perm in permutations(range(1, 7)):
        bay = tuple(tuple(perm[i * 2:(i + 1) * 2]) for i in range(3))
        key = canonical(bay)
        if key in unique:
            continue
        unique.add(key)
        if A.run_rule(bay, h, A.rule_tight_fit).moves != bfs_optimum(bay, h):
            fails.add(key)
    assert len(unique) == 120
    assert fails == {canonical(((3, 6), (2, 4), (1, 5)))}


def test_displayed_figures_agree_with_the_oracle():
    """Auch die angezeigten Kennzahlen: Untergrenze und Regeln gegen eine eigene Nachrechnung."""
    for sd in range(30):
        bay, h = make_bay(3, 3, sd), max_height(3)
        lb = sum(1 for s in bay for j, c in enumerate(s) if any(x < c for x in s[:j]))
        assert A.blocker_count(bay) == lb, sd
        assert lb <= bfs_optimum(bay, h), sd
