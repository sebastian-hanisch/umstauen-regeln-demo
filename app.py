"""Zielstapel wählen: Umstauen mit bekannter Abrufreihenfolge - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück 1 der Reihe „Umstauen: Untergrenze und Suche“. Eine Bucht aus Stapeln, eine bekannte Abrufreihenfolge: Liegt der nächste Container nicht oben,
müssen die darüber auf andere Stapel. Die Demo vergleicht drei Regeln für den Zielstapel mit dem bewiesenen Optimum, an einer Bucht, an 100 festen
Buchten und am kleinsten Gegenbeispiel. Die Lagenkurve ist vorberechnet (ums_bands.json).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ums_constants as C
from ums_evaluation import (
    Settings,
    analyse,
    comparison,
    counterexample,
    cell_stats,
    curve_points,
    extra_histogram,
    hubs,
    load_bands,
    sample_rows,
    step_lines,
    verdict_bay,
    verdict_counterexample,
    verdict_curve,
    verdict_sample,
)
from ums_layout import dunkles_design, kopf_css
from ums_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from ums_visualization import build_bay, build_curve, build_histogram

st.set_page_config(page_title="Zielstapel wählen – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return analyse(settings)


@st.cache_data(show_spinner=False)
def _rows(stacks, layers):
    return sample_rows(stacks, layers)


@st.cache_data(show_spinner=False)
def _bands():
    return load_bands()


@st.cache_data(show_spinner=False)
def _counterexample():
    return counterexample()


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ums_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("📦 Zielstapel wählen: Umstauen mit bekannter Abrufreihenfolge")
st.markdown(
    """
In einer **Bucht** stehen Container in Stapeln, nur der oberste ist erreichbar. Sie werden in einer **bekannten Reihenfolge** abgerufen. Liegt der nächste nicht oben, müssen die Container darüber **umgestapelt** werden, jeder **Hub** kostet. Entscheidend ist, **wohin** sie kommen: Wer einen Container auf einen früher gebrauchten setzt, muss ihn noch einmal anfassen. Die Demo vergleicht drei Regeln für den Zielstapel mit dem **bewiesenen Optimum**.

Weiter unten: die Abschnitte **🔬 Experiment** (100 feste Buchten, die Zahl der Lagen, das kleinste Gegenbeispiel), **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**. Dies ist das erste Stück der Reihe „Umstauen: Untergrenze und Suche“; die Frage, woher man weiß, wie weit das Optimum noch ist, führt zum nächsten.
"""
)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wohin-mit-der-oberen-kiste-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Container stehen in Stapeln und werden in bekannter Reihenfolge abgeholt. Liegt der gesuchte nicht oben, müssen die darüber auf andere Stapel gesetzt werden, und jedes Umsetzen kostet. Wohin damit? Man kann den niedrigsten Stapel nehmen, einen zufälligen, oder auf die Abrufnummern schauen: den Container möglichst so ablegen, dass er niemandem im Weg liegt, und sonst dort, wo er erst spät wieder stört. Die Demo vergleicht diese Regeln mit dem bewiesen besten Vorgehen. In allen gerechneten Größen kommt ihm die Regel mit den Nummern im Mittel am nächsten. Sie erreicht es aber nicht in allen, weil sie nur den nächsten Handgriff bedenkt. Die Lager sind klein und zufällig erzeugt, an einem echten Terminal wurde nichts gemessen.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/wohin-mit-der-oberen-kiste-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert das Umstauen", expanded=True):
    st.markdown(
        """
1. **Nächster Abruf:** Die Container haben Nummern, 1 kommt zuerst dran. Liegt die nächste Nummer oben auf ihrem Stapel, wird sie ohne Kosten entnommen.
2. **Blocker umstapeln:** Sonst werden die Container darüber nacheinander (oberster zuerst) auf einen anderen Stapel mit Platz gesetzt. Jeder Hub kostet 1. Nur die Container über dem gesuchten werden bewegt.
3. **Die Regel wählt den Zielstapel:** *Engste Passung* nimmt den Stapel, auf dem der Container nichts blockiert und dessen frühester Abruf ihm am nächsten liegt (gibt es keinen solchen, den Stapel, dessen frühester Abruf am spätesten ist); *Niedrigster Stapel* den mit den wenigsten Containern; *Zufall* irgendeinen mit Platz.
4. **Das Optimum:** Eine Suche über alle Möglichkeiten findet die kleinste Zahl von Hüben und beweist sie. Wie sie arbeitet, zeigen spätere Stücke der Reihe; hier ist sie der Maßstab.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Bucht**")
    stacks = st.slider("Stapel", *bounds("stacks_slider"), key="stacks_slider", help="Wie viele Stapel die Bucht hat.")
    layers = st.slider("Lagen je Stapel", *bounds("layers_slider"), key="layers_slider",
                       help=f"So viele Container stehen anfangs auf jedem Stapel. Die Höchsthöhe ist {C.EXTRA_LAYERS} Lagen mehr (Annahme dieser Demo).")
    seed = st.number_input("Bucht-Nummer (Seed)", *bounds("seed_input"), key="seed_input", step=1, help="Die Nummer bestimmt, wie die Abrufnummern auf die Plätze verteilt sind.")
    st.markdown("**Regel**")
    rule = st.selectbox("Regel für den Zielstapel", list(C.RULE_NAMES), format_func=C.RULE_NAMES.get, key="rule_select",
                        help="Welche Regel in der Ergebnis-Ansicht schrittweise gezeigt wird. Der Vergleich darunter zeigt immer alle drei.")
    st.button("🎲 Neue Bucht würfeln", width="stretch", on_click=randomize_seed)

sync_query_params({"stacks_slider": int(stacks), "layers_slider": int(layers), "seed_input": int(seed), "rule_select": int(rule)})

settings = Settings(int(stacks), int(layers), int(seed), int(rule))
a = _analysis(settings)
rule_key = C.RULE_OF[settings.rule]
trace = a.traces[rule_key]

# --- Ergebnis ------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Ergebnis")
m1, m2, m3 = st.columns(3)
# Delta immer als „mein Wert minus Referenz“; die Farbe regelt delta_color="inverse" (Vorzeichen-Falle, DEMO-PLAYBOOK §2).
m1.metric(f"Hübe: {C.RULE_NAMES[settings.rule]}", trace.moves, delta=trace.moves - a.optimum, delta_color="inverse", help="Delta: Hübe der Regel minus Optimum.")
m2.metric("Optimum (bewiesen)", a.optimum, delta="Referenz", delta_color="off")
m3.metric("Mindestens nötig", a.lower, delta="blockierende Container", delta_color="off", help="Jeder Container, der über einem früher abzurufenden liegt, muss mindestens einmal bewegt werden.")

if trace.moves > 0:
    step = st.slider("Schritt", 0, trace.moves, 0, key=f"step_{settings.stacks}_{settings.layers}_{settings.seed}_{settings.rule}",
                     help="0 ist die Ausgangsbucht, danach Hub für Hub.")
else:
    step = 0
if step == 0:
    shown, target, moved = trace.start, min(c for s in trace.start for c in s), None
    caption = "Ausgangsbucht. Der nächste Abruf ist grün, Container, die über einem früher abzurufenden liegen, sind rot."
else:
    s = trace.steps[step - 1]
    shown, target, moved = s.after, s.target, s.container
    caption = (f"Hub {step}: Container {s.container} lag über der {s.target} auf Stapel {s.src + 1} und kommt auf Stapel {s.dst + 1} (orange)."
               + (" Danach laufen alle weiteren Abrufe ohne Hub." if step == trace.moves else ""))
st.plotly_chart(build_bay(shown, a.height, target=target, moved=moved), width="stretch", key="chart_bay")
st.caption(caption)
if trace.moves == 0:
    st.caption("Diese Regel braucht an dieser Bucht keinen Hub.")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie nah kommt eine einfache Regel ans Optimum?")
table = ["| Regel | Hübe | Mehr als das Optimum |", "|---|---|---|"]
for r in comparison(a):
    table.append(f"| {r['name']} | {r['moves']} | {r['extra']} |")
table.append(f"| **Optimum (bewiesen)** | **{a.optimum}** | 0 |")
table.append(f"| Untergrenze (mindestens) | {a.lower} | – |")
st.markdown("\n".join(table))
kind, text = verdict_bay(a, settings.rule)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment: 100 feste Buchten ---------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Gilt das auch an 100 anderen Buchten?")
st.caption(f"Die Bucht-Nummern 0 bis {C.SAMPLE_SEEDS[-1]} bei {settings.stacks} Stapeln und {settings.layers} Lagen, alle Regeln und das Optimum je Bucht (nie eine einzelne Bucht als Befund).")
with st.spinner("Rechne 100 Buchten …"):
    rows = _rows(settings.stacks, settings.layers)
stat = cell_stats(rows)
st.plotly_chart(build_histogram({k: extra_histogram(rows, k) for k in C.RULE_KEYS}), width="stretch", key="chart_sample")
sample_table = ["| Regel | Buchten mit Optimum | Mehr, Mittel (Hübe) | Mehr, Mittel (%) | größte Lücke (Hübe) |", "|---|---|---|---|---|"]
for i, key in C.RULE_OF.items():
    sk = stat[key]
    sample_table.append(f"| {C.RULE_NAMES[i]} | {sk['optimal']} von {stat['n']} | {sk['extra_mean']:.2f} | {sk['rel_mean']:.0f} | {sk['extra_max']} |")
st.markdown("\n".join(sample_table))
st.caption(f"Das Optimum liegt im Mittel bei {stat['opt_mean']:.2f} Hüben. In {stat['zero']} der {stat['n']} Buchten ist es 0 (schon sortiert); diese Buchten zählen im Mittel in Prozent nicht mit (Division durch 0).")
kind, text = verdict_sample(rows)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment: Lagen -------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Wie hängt das von der Zahl der Lagen ab?")
st.caption(f"Je Zelle dieselben 100 festen Buchten; {settings.stacks} Stapel, 2 bis 4 Lagen. Die Zahlen sind vorberechnet (`generate_precomputed.py`).")
pts = curve_points(_bands(), settings.stacks)
st.plotly_chart(build_curve(pts), width="stretch", key="chart_curve")
kind, text = verdict_curve(pts, settings.stacks)
getattr(st, kind)(text)

st.markdown("---")

# --- Experiment: Gegenbeispiel -----------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment: Das kleinste Gegenbeispiel")
ce = _counterexample()
st.caption("3 Stapel mit je 2 Containern, Höchsthöhe 4. Unter allen 120 Buchten dieser Größe (bis auf Vertauschen der Stapel) ist es die einzige, an der die engste Passung das Optimum verfehlt.")
st.plotly_chart(build_bay(ce["bay"], ce["height"], target=1), width="stretch", key="chart_counter")
c1, c2 = st.columns(2)
with c1:
    st.markdown(f"**Engste Passung: {hubs(ce['tight'].moves)}**")
    st.markdown("\n".join(f"{i}. {line.split(': ', 1)[1]}" for i, line in enumerate(step_lines(ce["tight"]), 1)))
with c2:
    st.markdown(f"**Optimum: {hubs(ce['opt'].moves)}**")
    st.markdown("\n".join(f"{i}. {line.split(': ', 1)[1]}" for i, line in enumerate(step_lines(ce["opt"]), 1)))
kind, text = verdict_counterexample(ce["tight"].moves, ce["opt"].moves, ce["lower"], ce["often"])
getattr(st, kind)(text)

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Die ganze Abrufreihenfolge ist vorab bekannt** | Bei unbekannter oder nur geschätzter Reihenfolge fehlt der Regel ihre Grundlage; die Rangfolge der Regeln kann sich ändern. | spätere Stücke der Reihe (unbekannte Abrufreihenfolge, Einlagern) |
| **Nur Container über dem gesuchten werden bewegt** | Wer auch andere bewegen darf, kann manchmal Hübe sparen; hier nicht gemessen. | spätere Stücke der Reihe |
| **Volle Buchten, Höchsthöhe = Lagen + 2** | Bei teilgefüllten Buchten oder anderer Höchsthöhe gelten die gemessenen Anteile nicht; die Höchsthöhe ist eine Annahme dieser Demo. | – |
| **Die Regel schaut nur auf den Zustand jetzt** | Sie sieht nicht, dass sie einen Container später noch einmal bewegen muss (siehe das kleinste Gegenbeispiel). | Untergrenze und Suche in den nächsten Stücken |
| **Zahlen aus Zufallsbuchten** | Die Anteile sind Größenordnungen aus 100 festen Buchten je Zelle, keine Messung an einem echten Terminal oder Lager. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/wohin-mit-der-oberen-kiste-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist eine Bucht aus Stapeln mit einer Höchsthöhe, deren Container Abrufnummern tragen (kleiner = früher abzurufen). Gesucht ist eine Folge mit möglichst wenigen Hüben, die die Bucht leert. Die drei Regeln wählen dafür bei jedem Hub den Zielstapel.

| Symbol | Bedeutung |
|---|---|
| $s$, $H$ | Zahl der Stapel und Höchsthöhe eines Stapels |
| $\ell$ | Zahl der Container je Stapel am Anfang (Lagen) |
| $N$ | Zahl der Container; die Abrufnummern sind $1, \dots, N$ (1 wird zuerst abgerufen) |
| $c$ | der Container, der gerade umgesetzt werden muss (bzw. seine Nummer) |
| $m_j$ | kleinste Nummer auf Stapel $j$, also sein frühester Abruf ($\infty$, wenn er leer ist) |
| blockierend | ein Container, unter dem im selben Stapel eine kleinere Nummer liegt |
| Optimum | kleinste mögliche Zahl von Hüben |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/wohin-mit-der-oberen-kiste-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(
        r"""
**Gegeben:** eine Bucht aus $s$ Stapeln mit der Höchsthöhe $H$, anfangs jeder Stapel mit $\ell$ Containern, $H = \ell + 2$ (Annahme dieser Demo). Die Container tragen die Abrufnummern $1, \dots, N$ mit $N = s\ell$, die Nummer $k$ wird als $k$-te abgerufen.

**Gesucht:** eine Folge von Hüben mit möglichst wenigen Elementen. Ein Hub nimmt den obersten Container eines Stapels und setzt ihn auf einen anderen Stapel mit Platz. *Restricted:* Bewegt werden nur Container, die über der nächsten abzurufenden Nummer liegen. Liegt die nächste Nummer oben, wird sie ohne Kosten entnommen.

**Untergrenze.** Ein Container $c$ ist *blockierend*, wenn im selben Stapel unter ihm ein Container mit kleinerer Nummer liegt. Jeder blockierende Container muss mindestens einmal bewegt werden, also gilt $\text{Optimum} \ge \lvert\{\text{blockierende Container}\}\rvert$. Stück 2 behandelt, wie weit diese Schranke trägt.

**Engste Passung.** Für den Blocker $c$ und jeden anderen Stapel $j$ mit Platz sei $m_j$ die kleinste Nummer auf $j$ ($\infty$ bei leerem Stapel). Gibt es Stapel mit $m_j > c$, wird der mit kleinstem $m_j$ gewählt, sonst der mit größtem $m_j$ (kleinster Schaden). Gleichstände gibt es nur zwischen leeren Stapeln, sie sind gleichwertig.

**Optimum.** Iterative Vertiefung über das Hub-Budget, beginnend bei der Untergrenze, bis zur Lösung der engsten Passung (eine gültige Lösung, also eine obere Schranke). Je Budget wird gefragt, ob eine Fortsetzung mit höchstens so vielen Hüben existiert; Zustände werden bis auf Vertauschen der Stapel gemerkt, Teilbäume mit mehr blockierenden Containern als Budget fallen weg. Das erste machbare Budget ist das Optimum.

**Literatur.** Das Problem heißt in der Literatur Container Relocation Problem, auch Block Relocation Problem ([Galle u. a., arXiv 1703.04769](https://arxiv.org/abs/1703.04769)). Dort (Abschnitt 2.1.2) steht die Zielstapel-Regel „Expected Minmax“; bei vollständig bekannter Reihenfolge sind ihre beiden Fälle die der „engsten Passung“. Nach Galle u. a. knüpft sie an die MinMax-Regel von Caserta, Schwarze und Voß (2012) an und verallgemeinert sie; die Untergrenze über blockierende Container schreiben sie Kim und Hong (2006) zu. „Engste Passung“ ist der Name dieser Demo.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
