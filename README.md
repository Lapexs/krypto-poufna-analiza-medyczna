# Poufna analiza danych medycznych (Temat 4)

System demonstracyjny: **szpital** szyfruje wskaźniki pacjentów kluczem lekarza, **serwer zewnętrzny** liczy statystyki na ciphertextach (bez dostępu do surowych danych), szpital odszyfrowuje wynik.

## Architektura

```
[Szpital / lekarz]                    [Serwer w chmurze]
  - klucz prywatny CKKS                - tylko klucz publiczny
  - szyfruje x₁…xₙ                     - suma homomorficzna
  - wysyła ciphertexty  ──────────►   - średnia = suma/n
  - odszyfrowuje wynik  ◄──────────   - suma kwadratów (std)
```

Schemat: **CKKS** (approximate arithmetic) w bibliotece **TenSEAL** (Microsoft SEAL).

## Wymagania projektu vs implementacja

| Wymaganie | Jak realizujemy |
|-----------|-----------------|
| Dane medyczne | Generator syntetyczny (`src/dataset.py`), opcjonalnie eksport z [Synthea](https://github.com/synthetichealth/synthea) |
| PESEL | Pole testowe (nieprawdziwe numery) |
| Szyfrowanie u lekarza | `HospitalCrypto` w `src/hospital_client.py` |
| Analiza na serwerze | `src/cloud_server.py` |
| Ten sam wynik co bez szyfrowania | `run_demo.py` — porównanie średniej i odchylenia |
| Pomiar prędkości | `src/benchmark.py` — wykres vs liczba pacjentów |

**Mediana:** w pełnym FHE wymaga kosztownych porównań zaszyfrowanych. W raporcie: średnia i std w HE; mediana jako referencja plaintext + omówienie w `docs/TEORIA.md`.

## Uruchomienie

```bash
cd /Users/janmalek/Projects/krypto-poufna-analiza-medyczna
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_demo.py
```

## Struktura repozytorium

```
src/
  dataset.py          # dane syntetyczne + PESEL
  hospital_client.py  # szyfrowanie (szpital)
  cloud_server.py     # obliczenia (serwer)
  pipeline.py         # cały przepływ + weryfikacja
  benchmark.py        # pomiary czasu
  stats_plain.py      # referencja bez HE
docs/TEORIA.md        # materiał dla grupy
run_demo.py           # jeden skrypt demonstracyjny
```

## Podział pracy (2–3 osoby)

1. **Dane i scenariusz** — Synthea/CSV, RODO, opis pól (wiek, ciśnienie, PESEL).
2. **Kryptografia** — CKKS, klucze, `hospital_client` + `cloud_server`, dowód zgodności wyników.
3. **Ewaluacja** — benchmark, wykresy, wnioski (dlaczego HE jest wolniejsze, kiedy ma sens).

## Literatura

- Cheon et al., CKKS scheme
- Microsoft SEAL / TenSEAL documentation
- Gentry, homomorphic encryption (przegląd)
