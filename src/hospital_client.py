"""Szpital (lekarz): szyfrowanie danych i odszyfrowanie wyników."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import tenseal as ts

from .he_context import create_ckks_context


@dataclass
class HospitalCrypto:
    """Klucze pozostają u lekarza; serwer dostaje tylko kontekst publiczny."""

    context: ts.Context

    @classmethod
    def create(cls, poly_modulus_degree: int = 8192) -> "HospitalCrypto":
        return cls(create_ckks_context(poly_modulus_degree=poly_modulus_degree))

    def public_context_bytes(self) -> bytes:
        ctx_copy = self.context.copy()
        ctx_copy.make_context_public()
        return ctx_copy.serialize()

    def encrypt_values(self, values: np.ndarray) -> list[bytes]:
        return [self._encrypt_scalar(float(v)).serialize() for v in values]

    def _encrypt_scalar(self, value: float) -> ts.CKKSVector:
        return ts.ckks_vector(self.context, [value])

    def decrypt_scalar(self, blob: bytes) -> float:
        vec = ts.ckks_vector_from(self.context, blob)
        return float(vec.decrypt()[0])


def encrypt_column(values: np.ndarray, hospital: HospitalCrypto) -> list[bytes]:
    return hospital.encrypt_values(values)
