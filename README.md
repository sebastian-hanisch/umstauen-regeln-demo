# Zielstapel wählen: Umstauen mit bekannter Abrufreihenfolge – Streamlit-Demo

<!-- TODO nach dem Deploy: direkt hierher den Live-Link setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-umstauen-regeln-demo.streamlit.app/)** -->

Erstes Stück der Konzepte-Reihe **„Umstauen: Untergrenze und Suche“** für die Website „Sebastian Hanisch – Operations Research und Machine Learning“. Eine Bucht aus Stapeln, eine vollständig bekannte Abrufreihenfolge: Liegt der nächste Container nicht oben, müssen die Container darüber auf andere Stapel. Die Demo vergleicht drei Regeln für den Zielstapel mit dem **bewiesenen Optimum**, an einer Bucht, an 100 festen Buchten je Einstellung und am kleinsten Gegenbeispiel. Das Optimum ist hier der Maßstab; wie man es berechnet und beweist, zeigen die folgenden Stücke der Reihe. Verwandt, aber ein anderes Problem, ist die Fall-Demo `stapelplanung-demo`: dort kommen Container laufend an und werden ungefähr zum geschätzten Zeitpunkt abgeholt (Einlagern), hier ist die Bucht gefüllt und die ganze Reihenfolge bekannt.

## Warum dieses Problem

Beim Umstauen entscheidet **das Wohin**, wie oft man später wieder anfassen muss. Eine einfache Regel, die die bekannte Reihenfolge nutzt („engste Passung“), kommt dem Optimum bei 2 und 3 Lagen sehr nahe, bei 4 Lagen weniger, trifft es nicht immer, und ohne Untergrenze oder exakte Suche weiß man nicht, wie weit es noch ist. Die Demo zeigt beides: wie gut die einfache Regel ist und an welcher kleinen Bucht sie scheitert.

## Modell

Eine Bucht aus *s* Stapeln mit Höchsthöhe *H*; anfangs steht auf jedem Stapel dieselbe Zahl *ℓ* von Containern, und **H = ℓ + 2** (Annahme dieser Demo). Die Abrufnummern 1 bis *N* = *s*·*ℓ* sind zufällig verteilt; 1 wird zuerst abgerufen, nur der oberste Container eines Stapels ist erreichbar. Liegt die nächste Nummer oben, wird sie ohne Kosten entnommen, sonst werden die Container darüber nacheinander (oberster zuerst) auf andere Stapel mit Platz gesetzt, jeder **Hub** kostet 1 (**restricted**: nur Container über dem gesuchten werden bewegt). Gezählt wird die Gesamtzahl der Hübe. Formal im Expander „📐 Mathematische Formulierung“.

## Methodik

- **Engste Passung:** unter den Stapeln, deren frühester Abruf später als der des Blockers liegt, der mit dem kleinsten solchen Wert (ein leerer Stapel zählt als unendlich); gibt es keinen, der Stapel mit dem größten frühesten Abruf (kleinster Schaden). Gleichstände gibt es nur zwischen leeren Stapeln, sie sind gleichwertig.
- **Niedrigster Stapel:** der mit den wenigsten Containern, bei Gleichstand der kleinste Index.
- **Zufall:** irgendein Stapel mit Platz (Zufallsfolge aus der Bucht-Nummer).
- **Optimum:** exakte Suche mit iterativer Vertiefung über das Hub-Budget, beginnend bei der **Untergrenze** (blockierende Container, die über einem früher abzurufenden liegen), bis zur Lösung der engsten Passung; Zustände werden bis auf Vertauschen der Stapel gemerkt. Immer **bewiesen**, nie ein unbewiesener Wert. Alle angebotenen Größen (bis 5 Stapel × 4 Lagen) werden ohne Zeitgrenze bewiesen.
- **Abschnitte der App:** eine Bucht Schritt für Schritt mit Schrittregler und Vergleich aller Regeln; 100 feste Buchten (Bucht-Nummern 0 bis 99) für die gewählte Einstellung, live gerechnet; die Zahl der Lagen als vorberechnete Kurve (`ums_bands.json`, erzeugt von `generate_precomputed.py`, rund 15 Sekunden); das kleinste Gegenbeispiel.

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen sind Messungen an den festen Buchten 0 bis 99 je Einstellung (Python-Zufallsfolge, `random.shuffle`), nachgerechnet in `tests/test_claims.py`, `tests/test_presets.py` und `tests/test_oracle_umstauen_regeln.py`.

| Stapel × Lagen | Optimum (Mittel, Hübe) | Engste Passung: Buchten mit Optimum / Mehr in % / größte Lücke | Niedrigster Stapel: Buchten mit Optimum / Mehr in % | Zufall: Buchten mit Optimum / Mehr in % |
|---|---|---|---|---|
| 3 × 2 | 1,74 | 98 / 1 / 1 | 87 / 9 | 59 / 32 |
| 4 × 2 | 2,25 | 100 / 0 / 0 | 68 / 19 | 47 / 46 |
| 5 × 2 | 2,83 | 100 / 0 / 0 | 81 / 9 | 33 / 46 |
| 3 × 3 | 5,05 | 87 / 2 / 3 | 45 / 16 | 27 / 31 |
| 4 × 3 | 5,81 | 91 / 2 / 2 | 39 / 20 | 9 / 51 |
| 5 × 3 | 6,94 | 95 / 1 / 2 | 26 / 22 | 2 / 62 |
| 3 × 4 | 8,92 | 61 / 7 / 6 | 15 / 24 | 4 / 43 |
| 4 × 4 | 10,44 | 52 / 7 / 4 | 3 / 32 | 0 / 58 |
| 5 × 4 | 12,52 | 60 / 5 / 5 | 0 / 36 | 0 / 69 |

„Mehr in %“ ist der mittlere Mehraufwand gegenüber dem Optimum in Prozent des Optimums (Buchten mit Optimum 0 zählen nicht mit).

| Frage | Befund |
|---|---|
| **Wie gut ist die einfache Regel?** | In allen neun Einstellungen gilt: engste Passung vor niedrigstem Stapel vor Zufall beim mittleren Mehraufwand und, außer bei 5 × 4 (dort beide 0 von 100), auch bei den Buchten mit Optimum. Bei 4 × 3 braucht die engste Passung im Mittel 0,11 Hübe über dem Optimum, der niedrigste Stapel 1,17, der Zufall 3,01. |
| **Wie viel liegt an den Lagen?** | Bei 3, 4 und 5 Stapeln fällt der Anteil der Buchten mit Optimum bei der engsten Passung mit den Lagen (bei 4 Stapeln: 100, 91, 52 von 100 bei 2, 3 und 4 Lagen). |
| **Ist der Unterschied zum niedrigsten Stapel mehr als Rauschen?** | Bei 4 × 3 spart die engste Passung im Mittel 1,06 Hübe je Bucht, gepaart über dieselben Buchten rund 8,9 Standardfehler: klar. |
| **Gibt es kleine Buchten, an denen die engste Passung scheitert?** | Ja: 3 Stapel × 2 Lagen mit den Stapeln (3, 6), (2, 4), (1, 5) von unten nach oben. Unter allen 120 Buchten dieser Größe (bis auf Vertauschen der Stapel) ist es die einzige; Optimum 4, engste Passung 5, Untergrenze 3. Es gibt genau eine Hubfolge mit 4 Hüben; sie setzt die 5 zweimal um. |
| **Wie weit trägt die Untergrenze?** (Ausblick auf Stück 2) | Sie trifft das Optimum bei 2 Lagen in 67 bis 70 von 100 Buchten, bei 3 Lagen in 19 bis 25 und bei 4 Lagen in 1 bis 4. Die mittlere Lücke liegt bei 2 Lagen bei 0,30 bis 0,33 Hüben, bei 3 Lagen bei 1,25 bis 1,52 und bei 4 Lagen bei 3,00 bis 3,24 (größte Lücke 4 bei 3 Lagen, 7 bis 8 bei 4 Lagen). Gemessen nur an vollen Buchten. |
| **Gibt es schon sortierte Buchten?** | In diesen 100 Buchten gibt es sortierte nur bei 2 Lagen (Optimum 0 in 19, 6 und 3 von 100 Buchten bei 3, 4 und 5 Stapeln); bei 3 und 4 Lagen kam keine vor, sie sind dort aber nur selten, nicht unmöglich (Anteil 1/216 bei 3 × 3). |
| **Hängt „Niedrigster Stapel“ von der Gleichstandsregel ab?** | Kaum: bei umgekehrter Gleichstandsregel (größter statt kleinster Index) 6,98 gegen 7,00 Hübe im Mittel bei 4 × 3 und 13,83 gegen 13,73 bei 4 × 4. |

**Presets** (Eigenschaften in `tests/test_presets.py` und `tests/test_claims.py`): „Alltag“ (4 × 3, Bucht 11: Optimum 5, engste Passung 5, niedrigster Stapel 9, Zufall 8), „Das kleinste Gegenbeispiel“ (3 × 2, Bucht 6, Optimum 4, engste Passung 5), „Hoch gestapelt“ (4 × 4, Bucht 9: Optimum 10, engste Passung 11, niedrigster Stapel 16, Zufall 13), „Schon sortiert“ (3 × 2, Bucht 0: kein Hub).

## Ehrliche Grenzen

- **Die ganze Abrufreihenfolge ist bekannt.** Bei unbekannter oder geschätzter Reihenfolge fehlt der Regel die Grundlage; das ist Gegenstand späterer Stücke.
- **Restricted:** Es werden nur Container über dem gesuchten bewegt. Wer auch andere bewegen darf, kann Hübe sparen; hier nicht gemessen.
- **Volle Buchten, Höchsthöhe = Lagen + 2.** Teilgefüllte Buchten und andere Höchsthöhen sind nicht gemessen; die Aussagen zu den Lagen gelten für diese Bauweise. Die Rangfolge der Regeln kann bei anderer Höchsthöhe anders ausfallen.
- **Nur 3 bis 5 Stapel und 2 bis 4 Lagen.** Größere Buchten sind nicht gemessen; die Aussagen gelten nicht für Terminals mit Dutzenden Stapeln.
- **„Engste Passung“ ist der Name dieser Demo für eine bekannte Regel.** Bei vollständig bekannter Reihenfolge sind ihre beiden Fälle die der „Expected Minmax“-Regel bei [Galle u. a.](https://arxiv.org/abs/1703.04769) (Abschnitt 2.1.2), die dort an die MinMax-Regel von Caserta, Schwarze und Voß (2012) anknüpft und sie verallgemeinert.
- **Zahlen aus Zufallsbuchten:** Größenordnungen aus 100 festen Buchten je Zelle, keine Messung an einem echten Terminal oder Lager. Die Buchten hängen von der Zufallsfolge von Python (`random.shuffle`) ab; bei einer anderen Python-Version könnten sie abweichen (die CI prüft die Zahlen unter Linux).

## Verifikation

- **Kern:** Hub-Regeln und Untergrenze gegen Handrechnung an der Mini-Bucht (`tests/conftest.py`), unabhängiger Prüfer (`check_trace`) spielt jede Spur der drei Regeln und die optimale Folge nach; Optimum und Untergrenze sind invariant gegen Vertauschen der Stapel; keine Regel liegt unter dem Optimum.
- **Orakel:** Optimum gegen eine **Breitensuche** über alle Buchtzustände (ohne Symmetriebruch, Untergrenze und Budget) auf 3 × 2, 4 × 2 und 3 × 3, gegen eine **Aufzählung aller Wahlfolgen** auf 12 Containern; die Gegenbeispiel-Aussagen (einzige Gegenbucht unter 120, genau eine optimale Folge) werden über **alle 720 Anordnungen** von 3 × 2 nachgezählt. Der große Lauf vor dem Bau (5 Zellen × 200 Buchten, 0 Abweichungen) steht im Planungsordner der Reihe.
- **Zahlen im README:** jede Zahl der Befunde in `tests/test_claims.py`; die vorberechneten Bänder gegen eine frische Rechnung (`tests/test_presets.py`).
- **Verdikte:** reine Funktionen, jede Schwelle (zwei Standardfehler, zehn Punkte Unterschied der Kurve) und jede genannte Zahl an von Hand gesetzten Werten (`tests/test_verdicts.py`).
- **Presets und Oberfläche:** AppTest-Rauchtest (jeder Button, jeder Regler an Minimum und Maximum), Inhalt (Kennzahlen je Preset, Schrittregler, Regelwahl, Permalink), Layout (Schnellstart oben, fester Kopf, aktives Preset hervorgehoben), Footer, Laufzeit-Importe.
- **Abbildungen:** Farben je Rolle des Containers, feste Achsen, Kategorienachse des Histogramms.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App (Aufbau nach DEMO-PLAYBOOK §2) |
| `generate_precomputed.py` | erzeugt `ums_bands.json` (Kennzahlen je Zelle aus Stapelzahl und Lagen) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `ums_algorithm.py` | Kern: Abruf, Untergrenze, drei Regeln, exakte Suche, optimale Folge, unabhängiger Prüfer |
| `ums_bands.json` | vorberechnete Kennzahlen der 100 festen Buchten je Zelle |
| `ums_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Sonderbuchten, Presets |
| `ums_evaluation.py` | Analyse einer Bucht, Stichprobe, Bänder, Verdikte (reine Funktionen) |
| `ums_layout.py` | Fester Kopf (Stylesheet) |
| `ums_presets.py` | Permalink (Begrenzen), Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben), Zufalls-Seed-Button |
| `ums_scenario.py` | Buchten (Zufall aus Stapelzahl, Lagen und Nummer) |
| `ums_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `tests/` | Handrechnung, Orakel, Randfälle, Behauptungen, Verdikte, Presets, Abbildungen, AppTest, Layout, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **Wie das Optimum berechnet wird:** Tiefensuche, IDA\* mit Untergrenze, Symmetriebruch, ILP und Branch and Price sind die folgenden Stücke der Reihe; hier ist die Suche ein Maßstab ohne Erklärung.
- **Schärfere Untergrenzen:** die einfache Untergrenze wird nur als Zahl „mindestens N Hübe“ gezeigt.
- **Unrestricted-Variante** (auch andere Container dürfen bewegt werden), **Einlagern** bei geschätzter Abfahrt, **unbekannte Abrufreihenfolge**, **Pre-Marshalling** (Sortieren vor dem Abruf), lernbasierte Verfahren: spätere Stücke.
- **Größere Buchten, teilgefüllte Buchten, andere Höchsthöhen:** nicht gemessen.
- **PDF-Export:** nicht vorgesehen.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

105 Tests, rund eine Minute.

Gebaut mit Streamlit und Plotly.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
