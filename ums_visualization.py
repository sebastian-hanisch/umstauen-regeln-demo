"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import plotly.graph_objects as go

import ums_algorithm as A
import ums_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def blocker_cells(stacks) -> set:
    """Container, die über einem früher abzurufenden im selben Stapel liegen (Position (Stapel, Lage))."""
    out = set()
    for i, s in enumerate(stacks):
        lowest = A.INF
        for j, c in enumerate(s):
            if c > lowest:
                out.add((i, j))
            else:
                lowest = c
    return out


def build_bay(stacks, height, target=None, moved=None):
    """Die Bucht als Säulen: je Lage ein Balken mit der Abrufnummer. Grün: nächster Abruf, orange: gerade bewegter Container,
    rot: blockiert einen früher abzurufenden, grau-blau: übrige. `target` und `moved` sind Abrufnummern oder None."""
    blockers = blocker_cells(stacks)
    fig = go.Figure()
    xs = list(range(len(stacks)))
    for j in range(height):
        ys, colors, texts = [], [], []
        for i, s in enumerate(stacks):
            if j < len(s):
                c = s[j]
                ys.append(1)
                texts.append(str(c))
                colors.append(C.COLOR_MOVED if c == moved else C.COLOR_TARGET if c == target else C.COLOR_BLOCK if (i, j) in blockers else C.COLOR_CELL)
            else:
                ys.append(0)
                texts.append("")
                colors.append(C.COLOR_CELL)
        fig.add_trace(go.Bar(x=xs, y=ys, base=j, marker_color=colors, text=texts, textposition="inside", insidetextanchor="middle",
                             textfont=dict(color="#ffffff", size=16), width=0.78, showlegend=False,
                             hovertemplate="Abruf %{text}<extra></extra>", marker_line=dict(width=0)))
    fig.update_layout(barmode="overlay")
    fig.add_hline(y=height, line_dash="dot", line_color="rgba(128,128,128,0.7)", annotation_text="Höchsthöhe", annotation_position="top left")
    fig.update_xaxes(tickvals=xs, ticktext=[f"Stapel {i + 1}" for i in xs], showgrid=False)
    fig.update_yaxes(range=[0, height + 0.35], showticklabels=False, showgrid=False, zeroline=False)
    return _base(fig, height=48 * height + 90)


def build_histogram(rows_by_rule):
    """Verteilung des Mehraufwands: Zahl der Buchten mit 0, 1, 2, 3 und 4 oder mehr Hüben über dem Optimum, je Regel gruppiert.
    `rows_by_rule`: {Regelschlüssel: Liste der Zählungen}."""
    labels = ["optimal", "+1", "+2", "+3", "+4 oder mehr"]
    fig = go.Figure()
    for key, counts in rows_by_rule.items():
        fig.add_trace(go.Bar(x=labels, y=counts, name=C.RULE_NAMES[C.RULE_KEYS.index(key)], marker_color=C.COLOR_RULE[key],
                             hovertemplate="%{x}: %{y} Buchten<extra>%{fullData.name}</extra>"))
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Hübe über dem Optimum", type="category")   # sonst liest Plotly „+1“, „+2“ als Zahlen
    fig.update_yaxes(title_text="Zahl der Buchten")
    return _base(fig)


def build_curve(points):
    """Anteil der Buchten, in denen die Regel das Optimum trifft, über die Zahl der Lagen (eine Linie je Regel)."""
    xs = [p["layers"] for p in points]
    fig = go.Figure()
    for key in C.RULE_KEYS:
        fig.add_trace(go.Scatter(x=xs, y=[100.0 * p[key]["optimal"] / p["n"] for p in points], mode="lines+markers", name=C.RULE_NAMES[C.RULE_KEYS.index(key)],
                                 line=dict(color=C.COLOR_RULE[key], width=3), hovertemplate="%{x} Lagen: %{y:.0f} % der Buchten<extra>%{fullData.name}</extra>"))
    fig.update_xaxes(title_text="Lagen je Stapel", tickvals=xs)
    fig.update_yaxes(title_text="Buchten mit Optimum (%)", range=[-3, 103])
    return _base(fig)
