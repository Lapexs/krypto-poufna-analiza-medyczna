"""Wskaźniki statystyczne na jawnych danych (referencja)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_stats(series: pd.Series | np.ndarray) -> dict[str, float]:
    x = np.asarray(series, dtype=float)
    return {
        "count": float(len(x)),
        "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "std": float(np.std(x, ddof=0)),
        "min": float(np.min(x)),
        "max": float(np.max(x)),
    }
