"""Erzeugt ums_bands.json: Kennzahlen der 100 festen Buchten (Seeds 0 bis 99) je Zelle aus Stapelzahl (3 bis 5) und Lagen (2 bis 4).

    python generate_precomputed.py

Rechenzeit rund eine halbe Minute. Dieselben Funktionen wie die App (`ums_evaluation.sample_rows`, `cell_stats`); die Datei
speichert nur Kennzahlen, keine Zeilen. tests/test_precomputed.py rechnet einzelne Zellen neu und vergleicht."""

import json
import sys

import ums_constants as C
import ums_evaluation as ev

sys.stdout.reconfigure(encoding="utf-8")


def main():
    bands = {}
    for stacks in C.STACK_CURVE:
        for layers in C.LAYER_CURVE:
            rows = ev.sample_rows(stacks, layers)
            bands[ev.band_key(stacks, layers)] = ev.cell_stats(rows)
            print(f"{stacks} Stapel x {layers} Lagen: fertig", flush=True)
    ev.BANDS_FILE.write_text(json.dumps(bands, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("geschrieben:", ev.BANDS_FILE.name)


if __name__ == "__main__":
    main()
