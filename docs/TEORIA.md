# Materiał dla grupy projektowej

## 1. Problem biznesowy

Szpital chce wykonać analizę statystyczną (średnia ciśnienia, cholesterolu itd.) na **zespołach pacjentów**, korzystając z mocy obliczeniowej firmy zewnętrznej, ale **bez przekazywania jawnych danych osobowych** (PESEL, wyniki badań).

## 2. Szyfrowanie homomorficzne (FHE)

Zwykłe szyfrowanie: `E(x)` — serwer nie widzi `x`, ale też **nie może liczyć** na `E(x)`.

FHE: operacje na ciphertextach odpowiadają operacjom na plaintextach:

- `Dec(E(a) + E(b)) ≈ a + b`
- `Dec(E(a) * k) ≈ a * k` (k stała publiczna)

Dzięki temu serwer może **zsumować** zaszyfrowane wartości ciśnienia, a szpital po odszyfrowaniu sumy obliczy średnią (lub serwer zrobi `suma / n` przez mnożenie przez `1/n`).

**Klucz prywatny** zostaje u lekarza. Serwer dostaje tylko **klucz publiczny** i ciphertexty.

## 3. Dlaczego CKKS?

- **BFV/BGV** — liczby całkowite (dobre do zliczania).
- **CKKS** — liczby rzeczywiste przybliżone (ciśnienie, glukoza, BMI).

Używamy biblioteki **TenSEAL** (Python) opartej na **Microsoft SEAL**.

## 4. Co liczymy homomorficznie?

| Statystyka | HE? | Uwagi |
|------------|-----|--------|
| Suma | tak | łańcuch dodawań ciphertextów |
| Średnia | tak | suma + mnożenie przez `1/n` |
| Wariancja / std | częściowo | `sum(x²)/n - mean²` — potrzebne `E(x)²` (mnożenie ciphertextów) |
| Mediana | trudne | wymaga porównań; w projekcie: omówienie + referencja plaintext |

## 5. Model zagrożeń (uproszczony)

- **Serwer uczciwy ale ciekawski** — widzi tylko ciphertexty; nie powinien odgadywać danych (przy poprawnych parametrach CKKS).
- **Nie chronimy przed:** wyciekiem klucza u lekarza, atakiem na implementację, side-channel.
- **PESEL w CSV** — w realnym systemie **nie szyfrujemy PESEL razem ze statystyką w jednym wektorze** bez analizy polityki; w demo PESEL jest tylko polem identyfikacyjnym do pokazania wrażliwości danych.

## 6. Weryfikacja „ten sam wynik”

`run_demo.py` porównuje:

- `mean`, `std` z NumPy (plaintext)
- wynik po pipeline HE

Dopuszczalny błąd: CKKS jest **przybliżający** (np. tolerancja 0.5 mmHg).

## 7. Benchmark — co pokazać na wykresie

Oś X: liczba pacjentów `n`. Oś Y: czas [ms]:

- plaintext (μs–ms)
- szyfrowanie (rosną liniowo z n — jeden ciphertext na pacjenta w naszej implementacji)
- obliczenia serwera
- odszyfrowanie

**Wniosek dla raportu:** FHE daje prywatność kosztem czasu i rozmiaru danych; sensowne dla małych/średnich batchy lub regulacji prawnych.

## 8. Synthea (opcjonalnie)

1. Pobierz Synthea, wygeneruj `Patient.csv` / `Observations.csv`.
2. Wybierz obserwacje (np. systolic blood pressure LOINC `8480-6`).
3. Zmapuj do kolumn w `pacjenci.csv`.
4. PESEL dodaj skryptem (nie występuje w Synthea).

## 9. Pytania na obronę

- Czym różni się FHE od HTTPS? (HTTPS chroni transfer, ale serwer widzi dane po odszyfrowaniu.)
- Kto zna klucz prywatny?
- Dlaczego mediana jest trudna?
- Co to jest `global_scale` w CKKS?
