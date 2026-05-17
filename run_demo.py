#!/usr/bin/env python3
"""Demonstracja: ten sam wynik co plaintext + krótki benchmark."""

import os

os.environ.setdefault("MPLBACKEND", "Agg")

from pathlib import Path

import pandas as pd

from src.benchmark import benchmark_sizes, plot_benchmark
from src.dataset import save_dataset
from src.pipeline import compare_column


def main() -> None:
    root = Path(__file__).resolve().parent
    data_path = root / "data" / "pacjenci.csv"
    save_dataset(data_path, n=200)
    df = pd.read_csv(data_path)

    print("=" * 60)
    print("POUFNA ANALIZA DANYCH MEDYCZNYCH — demonstracja CKKS (TenSEAL)")
    print("=" * 60)
    print(f"Pacjentów: {len(df)} | kolumny: {', '.join(c for c in df.columns if c not in ('patient_id','pesel'))}")
    print()

    for col in ["cisnienie_skurczowe", "cholesterol_ldl", "glukoza_na_czczo"]:
        r = compare_column(df, col)
        print(f"--- {col} ---")
        print(f"  Plaintext średnia: {r['plaintext']['mean']:.4f}")
        print(f"  HE średnia:        {r['he_mean']:.4f}  OK={r['mean_match']}")
        print(f"  Plaintext std:     {r['plaintext']['std']:.4f}")
        print(f"  HE std:            {r['he_std']:.4f}  OK={r['std_match']}")
        print(f"  Plaintext mediana: {r['plaintext']['median']:.4f}  (tylko referencja)")
        print(f"  Czas HE łącznie:   {r['timing'].total_s:.3f} s")
        print()

    print("Benchmark skalowania (może potrwać kilka minut)...")
    sizes = [10, 25, 50, 100]
    bench = benchmark_sizes(sizes)
    print(bench.to_string(index=False))
    plot_benchmark(bench, root / "results" / "benchmark_scaling.png")
    print(f"\nWykres: {root / 'results' / 'benchmark_scaling.png'}")


if __name__ == "__main__":
    main()
