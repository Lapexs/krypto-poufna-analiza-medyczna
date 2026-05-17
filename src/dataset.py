"""Generowanie syntetycznego zbioru danych medycznych (Synthea-like)."""

from __future__ import annotations

import random
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)


def _pesel_checksum(digits: list[int]) -> int:
    weights = [1, 3, 7, 9, 1, 3, 7, 9, 1, 3]
    return (10 - sum(d * w for d, w in zip(digits, weights)) % 10) % 10


def generate_pesel(birth_year: int, birth_month: int, birth_day: int, sex: str) -> str:
    """PESEL testowy (nie rejestrowany w rejestrze) — tylko do projektu."""
    yy = birth_year % 100
    mm = birth_month + (20 if birth_year >= 2000 else 0)
    dd = birth_day
    serial = RNG.integers(0, 1000)
    if sex.lower() in ("m", "male", "mężczyzna"):
        serial = serial if serial % 2 == 1 else (serial + 1) % 1000
    else:
        serial = serial if serial % 2 == 0 else (serial + 1) % 1000
    base = [yy // 10, yy % 10, mm // 10, mm % 10, dd // 10, dd % 10]
    base += [serial // 100, (serial // 10) % 10, serial % 10]
    base.append(_pesel_checksum(base))
    return "".join(str(d) for d in base)


def generate_patients(n: int = 200, seed: int = 42) -> pd.DataFrame:
    RNG = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        age = int(RNG.integers(18, 91))
        birth_year = 2026 - age
        month = int(RNG.integers(1, 13))
        day = int(RNG.integers(1, 29))
        sex = "M" if RNG.random() < 0.5 else "F"
        pesel = generate_pesel(birth_year, month, day, sex)
        rows.append(
            {
                "patient_id": f"P{i+1:04d}",
                "pesel": pesel,
                "wiek": age,
                "cisnienie_skurczowe": int(RNG.normal(125, 18)),
                "cisnienie_rozkurczowe": int(RNG.normal(78, 12)),
                "cholesterol_ldl": int(RNG.normal(115, 35)),
                "glukoza_na_czczo": round(float(RNG.normal(95, 18)), 1),
                "bmi": round(float(RNG.normal(27, 5)), 1),
            }
        )
    return pd.DataFrame(rows)


def save_dataset(path: Path, n: int = 200) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    df = generate_patients(n)
    df.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "pacjenci.csv"
    save_dataset(out)
    print(f"Zapisano {out}")
