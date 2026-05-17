"""Serwer zewnętrzny: obliczenia na zaszyfrowanych danych (bez klucza prywatnego)."""

from __future__ import annotations

import tenseal as ts


def _load_vector(public_ctx: ts.Context, blob: bytes) -> ts.CKKSVector:
    return ts.ckks_vector_from(public_ctx, blob)


def homomorphic_sum(ciphertexts: list[bytes], public_ctx: ts.Context) -> bytes:
    if not ciphertexts:
        raise ValueError("Brak ciphertextów")
    acc = _load_vector(public_ctx, ciphertexts[0])
    for blob in ciphertexts[1:]:
        acc = acc + _load_vector(public_ctx, blob)
    return acc.serialize()


def homomorphic_sum_of_squares(
    ciphertexts: list[bytes], public_ctx: ts.Context
) -> bytes:
    """sum(x_i^2) przez mnożenie ciphertext * plaintext — serwer zna x w postaci... 
    W CKKS: enc(x) * enc(x) wymaga relin; używamy enc(x) * x jako skalar jawny — 
    NIE: to ujawniałoby x serwerowi.

    Poprawnie: enc(x)^2 homomorficznie (mnożenie dwa ciphertexty).
    """
    if not ciphertexts:
        raise ValueError("Brak ciphertextów")
    v0 = _load_vector(public_ctx, ciphertexts[0])
    acc = v0 * v0
    for blob in ciphertexts[1:]:
        v = _load_vector(public_ctx, blob)
        acc = acc + (v * v)
    return acc.serialize()


def homomorphic_mean_from_sum(sum_blob: bytes, n: int, public_ctx: ts.Context) -> bytes:
    """Średnia = suma / n; dzielenie przez stałą publiczną jest dozwolone w CKKS."""
    total = _load_vector(public_ctx, sum_blob)
    inv_n = 1.0 / n
    return (total * inv_n).serialize()
