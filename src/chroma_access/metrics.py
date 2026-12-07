"""Metricas normativas WCAG 2.2 (luminancia e contraste) e distancia perceptual CIEDE2000."""

from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .color_spaces import hex_to_rgb, rgb_to_hex, srgb_to_linear, rgb_to_lab
from .simulation import CVDType, simulate_cvd_rgb


@dataclass(frozen=True)
class PairAuditResult:
    """Resultado da auditoria entre um par de cores em um cenario de visao."""
    index_a: int
    index_b: int
    hex_a: str
    hex_b: str
    cvd_type: CVDType
    contrast_ratio: float
    wcag_status: str
    delta_e_00: float
    is_distinguishable: bool


def relative_luminance(srgb: np.ndarray) -> float:
    """Calcula a luminancia relativa L conforme especificacao W3C WCAG 2.2."""
    lin = srgb_to_linear(srgb)
    return float(0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])


def contrast_ratio(srgb_a: np.ndarray, srgb_b: np.ndarray) -> float:
    """Calcula a razao de contraste WCAG 2.2 no intervalo [1.0, 21.0]."""
    lum_a = relative_luminance(srgb_a)
    lum_b = relative_luminance(srgb_b)
    l_max = max(lum_a, lum_b)
    l_min = min(lum_a, lum_b)
    return (l_max + 0.05) / (l_min + 0.05)


def wcag_level(cr: float) -> str:
    """Classifica a razao de contraste segundo os criterios de sucesso da WCAG 2.2."""
    if cr >= 7.0:
        return "AAA (Texto/UI)"
    if cr >= 4.5:
        return "AA (Texto Normal)"
    if cr >= 3.0:
        return "AA (Graficos/UI)"
    return "Reprovado (< 3.0:1)"


def ciede2000(lab1: np.ndarray, lab2: np.ndarray) -> float:
    """Calcula a diferenca perceptual CIEDE2000 (Delta E 00) entre duas cores CIELAB."""
    L1, a1, b1 = float(lab1[0]), float(lab1[1]), float(lab1[2])
    L2, a2, b2 = float(lab2[0]), float(lab2[1]), float(lab2[2])

    C1 = np.hypot(a1, b1)
    C2 = np.hypot(a2, b2)
    C_bar = 0.5 * (C1 + C2)

    G = 0.5 * (1.0 - np.sqrt((C_bar ** 7) / (C_bar ** 7 + 25.0 ** 7)))
    a1_prime = (1.0 + G) * a1
    a2_prime = (1.0 + G) * a2

    C1_prime = np.hypot(a1_prime, b1)
    C2_prime = np.hypot(a2_prime, b2)

    h1_prime = np.degrees(np.arctan2(b1, a1_prime)) % 360.0
    h2_prime = np.degrees(np.arctan2(b2, a2_prime)) % 360.0

    dL_prime = L2 - L1
    dC_prime = C2_prime - C1_prime

    if C1_prime * C2_prime == 0.0:
        dh_prime = 0.0
    elif abs(h2_prime - h1_prime) <= 180.0:
        dh_prime = h2_prime - h1_prime
    elif (h2_prime - h1_prime) > 180.0:
        dh_prime = (h2_prime - h1_prime) - 360.0
    else:
        dh_prime = (h2_prime - h1_prime) + 360.0

    dH_prime = 2.0 * np.sqrt(C1_prime * C2_prime) * np.sin(np.radians(dh_prime / 2.0))

    L_bar_prime = 0.5 * (L1 + L2)
    C_bar_prime = 0.5 * (C1_prime + C2_prime)

    if C1_prime * C2_prime == 0.0:
        h_bar_prime = h1_prime + h2_prime
    elif abs(h1_prime - h2_prime) <= 180.0:
        h_bar_prime = 0.5 * (h1_prime + h2_prime)
    elif (h1_prime + h2_prime) < 360.0:
        h_bar_prime = 0.5 * (h1_prime + h2_prime + 360.0)
    else:
        h_bar_prime = 0.5 * (h1_prime + h2_prime - 360.0)

    T = (
        1.0
        - 0.17 * np.cos(np.radians(h_bar_prime - 30.0))
        + 0.24 * np.cos(np.radians(2.0 * h_bar_prime))
        + 0.32 * np.cos(np.radians(3.0 * h_bar_prime + 6.0))
        - 0.20 * np.cos(np.radians(4.0 * h_bar_prime - 63.0))
    )

    d_theta = 30.0 * np.exp(-(((h_bar_prime - 275.0) / 25.0) ** 2))
    RC = 2.0 * np.sqrt((C_bar_prime ** 7) / (C_bar_prime ** 7 + 25.0 ** 7))
    SL = 1.0 + (0.015 * ((L_bar_prime - 50.0) ** 2)) / np.sqrt(20.0 + ((L_bar_prime - 50.0) ** 2))
    SC = 1.0 + 0.045 * C_bar_prime
    SH = 1.0 + 0.015 * C_bar_prime * T
    RT = -np.sin(np.radians(2.0 * d_theta)) * RC

    term_L = dL_prime / SL
    term_C = dC_prime / SC
    term_H = dH_prime / SH

    return float(np.sqrt(term_L ** 2 + term_C ** 2 + term_H ** 2 + RT * term_C * term_H))


def audit_palette(
    hex_colors: list[str],
    min_delta_e: float = 15.0,
    min_cr: float = 3.0,
) -> list[PairAuditResult]:
    """Audita todos os pares distintos de uma paleta em visao normal e nos 3 tipos de CVD."""
    rgbs = [hex_to_rgb(h) for h in hex_colors]
    results: list[PairAuditResult] = []

    for cvd in CVDType:
        sim_rgbs = [simulate_cvd_rgb(rgb, cvd) for rgb in rgbs]
        sim_labs = [rgb_to_lab(srgb) for srgb in sim_rgbs]
        sim_hexes = [rgb_to_hex(srgb) for srgb in sim_rgbs]

        n = len(sim_rgbs)
        for i in range(n):
            for j in range(i + 1, n):
                cr = contrast_ratio(sim_rgbs[i], sim_rgbs[j])
                de = ciede2000(sim_labs[i], sim_labs[j])
                ok = (de >= min_delta_e) and (cr >= min_cr)
                results.append(
                    PairAuditResult(
                        index_a=i,
                        index_b=j,
                        hex_a=sim_hexes[i],
                        hex_b=sim_hexes[j],
                        cvd_type=cvd,
                        contrast_ratio=round(cr, 2),
                        wcag_status=wcag_level(cr),
                        delta_e_00=round(de, 2),
                        is_distinguishable=ok,
                    )
                )
    return results
