"""Pełny przepływ: szpital → serwer → szpital + porównanie z plaintext."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np
import pandas as pd
import tenseal as ts

from .cloud_server import homomorphic_mean_from_sum, homomorphic_sum, homomorphic_sum_of_squares
from .hospital_client import HospitalCrypto
from .stats_plain import compute_stats


@dataclass
class HETiming:
    encrypt_s: float
    server_sum_s: float
    server_mean_s: float
    decrypt_s: float
    total_s: float


@dataclass
class HEResults:
    mean: float
    std: float
    sum_val: float
    timing: HETiming


def run_he_pipeline(values: np.ndarray, hospital: HospitalCrypto | None = None) -> HEResults:
    hospital = hospital or HospitalCrypto.create()
    n = len(values)

    t0 = time.perf_counter()
    encrypted = hospital.encrypt_values(values)
    t1 = time.perf_counter()

    pub = hospital.context.copy()
    pub.make_context_public()

    t2 = time.perf_counter()
    sum_blob = homomorphic_sum(encrypted, pub)
    t3 = time.perf_counter()

    mean_blob = homomorphic_mean_from_sum(sum_blob, n, pub)
    t4 = time.perf_counter()

    sum_sq_blob = homomorphic_sum_of_squares(encrypted, pub)
    t5 = time.perf_counter()

    sum_val = hospital.decrypt_scalar(sum_blob)
    mean_val = hospital.decrypt_scalar(mean_blob)
    sum_sq = hospital.decrypt_scalar(sum_sq_blob)
    t6 = time.perf_counter()

    variance = (sum_sq / n) - (mean_val**2)
    std_val = float(np.sqrt(max(variance, 0.0)))

    timing = HETiming(
        encrypt_s=t1 - t0,
        server_sum_s=t3 - t2,
        server_mean_s=t4 - t3,
        decrypt_s=t6 - t5,
        total_s=t6 - t0,
    )
    return HEResults(mean=mean_val, std=std_val, sum_val=sum_val, timing=timing)


def compare_column(df: pd.DataFrame, column: str, tolerance: float = 0.5) -> dict:
    values = df[column].to_numpy(dtype=float)
    plain = compute_stats(values)
    he = run_he_pipeline(values)

    mean_ok = abs(plain["mean"] - he.mean) < tolerance
    std_ok = abs(plain["std"] - he.std) < tolerance * 2

    return {
        "column": column,
        "plaintext": plain,
        "he_mean": he.mean,
        "he_std": he.std,
        "mean_match": mean_ok,
        "std_match": std_ok,
        "timing": he.timing,
        "note_median": (
            "Mediana wymaga porównań zaszyfrowanych — kosztowna w FHE; "
            "w raporcie liczymy medianę lokalnie na referencji."
        ),
    }
