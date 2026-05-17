"""Wspólny kontekst CKKS (TenSEAL / Microsoft SEAL)."""

from __future__ import annotations

import tenseal as ts


def create_ckks_context(
    poly_modulus_degree: int = 8192,
    coeff_mod_bit_sizes: list[int] | None = None,
    global_scale: float = 2**40,
) -> ts.Context:
    if coeff_mod_bit_sizes is None:
        coeff_mod_bit_sizes = [60, 40, 40, 60]
    ctx = ts.context(
        ts.SCHEME_TYPE.CKKS,
        poly_modulus_degree=poly_modulus_degree,
        coeff_mod_bit_sizes=coeff_mod_bit_sizes,
    )
    ctx.global_scale = global_scale
    ctx.generate_galois_keys()
    ctx.generate_relin_keys()
    return ctx


def serialize_context(ctx: ts.Context) -> bytes:
    return ctx.serialize(save_secret_key=True)


def load_context(blob: bytes) -> ts.Context:
    return ts.context_from(blob)
