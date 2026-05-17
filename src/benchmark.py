"""Pomiar czasu obliczeń vs rozmiar zbioru."""

from __future__ import annotations

import json
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .dataset import generate_patients
from .pipeline import run_he_pipeline
from .stats_plain import compute_stats


def benchmark_sizes(sizes: list[int], column: str = "cisnienie_skurczowe") -> pd.DataFrame:
    rows = []
    for n in sizes:
        df = generate_patients(n, seed=42)
        values = df[column].to_numpy(dtype=float)

        t0 = time.perf_counter()
        compute_stats(values)
        plain_s = time.perf_counter() - t0

        he = run_he_pipeline(values)
        rows.append(
            {
                "n": n,
                "plain_s": plain_s,
                "he_encrypt_s": he.timing.encrypt_s,
                "he_server_s": he.timing.server_sum_s + he.timing.server_mean_s,
                "he_decrypt_s": he.timing.decrypt_s,
                "he_total_s": he.timing.total_s,
                "speedup_ratio": plain_s / he.timing.total_s if he.timing.total_s else 0,
            }
        )
    return pd.DataFrame(rows)


def plot_benchmark(df: pd.DataFrame, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(df["n"], df["plain_s"] * 1000, "o-", label="Plaintext (ms)")
    ax.plot(df["n"], df["he_total_s"] * 1000, "s-", label="Homomorficzne łącznie (ms)")
    ax.plot(df["n"], df["he_encrypt_s"] * 1000, "^--", label="Szyfrowanie (ms)")
    ax.plot(df["n"], df["he_server_s"] * 1000, "v--", label="Serwer HE (ms)")
    ax.set_xlabel("Liczba pacjentów (n)")
    ax.set_ylabel("Czas [ms]")
    ax.set_title("Skalowanie czasu obliczeń")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    sizes = [10, 25, 50, 100, 150, 200]
    df = benchmark_sizes(sizes)
    results_dir = root / "results"
    results_dir.mkdir(exist_ok=True)
    csv_path = results_dir / "benchmark.csv"
    df.to_csv(csv_path, index=False)
    plot_benchmark(df, results_dir / "benchmark_scaling.png")
    print(df.to_string(index=False))
    print(f"\nZapisano: {csv_path}")


if __name__ == "__main__":
    main()
