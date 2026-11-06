"""Abbildungen: Farben je Rolle des Containers, feste Achsen, Kategorienachse des Histogramms."""

import ums_constants as C
import ums_evaluation as ev
import ums_visualization as V


def _cell_colors(fig):
    """{Abrufnummer: Farbe} aus den Balken (Text = Nummer)."""
    out = {}
    for tr in fig.data:
        for txt, color in zip(tr.text, tr.marker.color):
            if txt:
                out[int(txt)] = color
    return out


def test_bay_colours_by_role(mini):
    bay, h = mini
    fig = V.build_bay(bay, h, target=1)
    cols = _cell_colors(fig)
    assert cols[1] == C.COLOR_TARGET                                   # nächster Abruf
    assert cols[6] == cols[4] == cols[5] == C.COLOR_BLOCK              # blockierende Container
    assert cols[3] == cols[2] == C.COLOR_CELL                          # Unterste Container blockieren nichts
    cols = _cell_colors(V.build_bay(bay, h, target=1, moved=5))
    assert cols[5] == C.COLOR_MOVED                                    # der bewegte Container hat Vorrang vor der Blockierfarbe


def test_bay_shows_every_container_once_and_no_empty_labels(mini):
    bay, h = mini
    fig = V.build_bay(bay, h)
    assert sorted(_cell_colors(fig)) == [1, 2, 3, 4, 5, 6]
    assert len(fig.data) == h


def test_blocker_cells_by_position():
    assert V.blocker_cells(((3, 6), (2, 4), (1, 5))) == {(0, 1), (1, 1), (2, 1)}
    assert V.blocker_cells(((5, 3), (2, 1))) == set()


def test_axes_are_locked_in_every_figure():
    a = ev.analyse(ev.Settings())
    rows = ev.sample_rows(3, 2)
    figs = [V.build_bay(a.bay, a.height), V.build_histogram({k: ev.extra_histogram(rows, k) for k in C.RULE_KEYS}),
            V.build_curve(ev.curve_points(ev.load_bands(), 4))]
    for fig in figs:
        assert fig.layout.xaxis.fixedrange is True and fig.layout.yaxis.fixedrange is True


def test_histogram_axis_is_categorical_and_has_three_rules():
    rows = ev.sample_rows(3, 2)
    fig = V.build_histogram({k: ev.extra_histogram(rows, k) for k in C.RULE_KEYS})
    assert fig.layout.xaxis.type == "category" and len(fig.data) == 3
    assert list(fig.data[0].x) == ["optimal", "+1", "+2", "+3", "+4 oder mehr"]


def test_curve_has_one_line_per_rule_in_percent():
    pts = ev.curve_points(ev.load_bands(), 3)
    fig = V.build_curve(pts)
    assert len(fig.data) == 3 and list(fig.data[0].x) == [2, 3, 4]
    assert list(fig.data[0].y) == [98.0, 87.0, 61.0]                   # engste Passung bei 3 Stapeln
