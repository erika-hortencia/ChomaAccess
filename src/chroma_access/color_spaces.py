"""Conversoes matematicas entre espacos de cores (HEX, sRGB, RGB Linear, XYZ D65 e CIELAB)."""

from __future__ import annotations
import numpy as np

# Matriz padrao IEC 61966-2-1: sRGB linear -> CIE XYZ (iluminante D65)
M_RGB_TO_XYZ = np.array([
    [0.4124564, 0.3575761, 0.1804375],
    [0.2126729, 0.7151522, 0.0721750],
    [0.0193339, 0.1191920, 0.9503041],
], dtype=np.float64)

M_XYZ_TO_RGB = np.linalg.inv(M_RGB_TO_XYZ)

# Ponto branco de referencia CIE D65
D65_WHITE = np.array([0.95047, 1.00000, 1.08883], dtype=np.float64)


def hex_to_rgb(hex_color: str) -> np.ndarray:
    """Converte string hexadecimal (#RRGGBB ou RRGGBB) para vetor sRGB normalizado [0, 1]."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Codigo hexadecimal invalido: '{hex_color}'. Use o formato #RRGGBB.")
    r = int(cleaned[0:2], 16) / 255.0
    g = int(cleaned[2:4], 16) / 255.0
    b = int(cleaned[4:6], 16) / 255.0
    return np.array([r, g, b], dtype=np.float64)


def rgb_to_hex(rgb: np.ndarray) -> str:
    """Converte vetor sRGB normalizado [0, 1] para string hexadecimal #RRGGBB."""
    clipped = np.clip(np.asarray(rgb, dtype=np.float64), 0.0, 1.0)
    r, g, b = (np.round(clipped * 255.0)).astype(int)
    return f"#{r:02X}{g:02X}{b:02X}"


def srgb_to_linear(srgb: np.ndarray) -> np.ndarray:
    """Aplica expansao gama inversa (IEC 61966-2-1) para obter intensidade luminosa linear."""
    c = np.clip(np.asarray(srgb, dtype=np.float64), 0.0, 1.0)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(linear: np.ndarray) -> np.ndarray:
    """Aplica compressao gama padrao sRGB a partir de valores lineares."""
    c = np.clip(np.asarray(linear, dtype=np.float64), 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * (c ** (1.0 / 2.4)) - 0.055)


def rgb_to_lab(srgb: np.ndarray) -> np.ndarray:
    """Converte sRGB [0, 1] (vetor 1D ou array N x 3) para o espaco perceptual CIELAB (L*, a*, b*)."""
    arr = np.asarray(srgb, dtype=np.float64)
    single = arr.ndim == 1
    if single:
        arr = arr[np.newaxis, :]

    lin = srgb_to_linear(arr)
    xyz = lin @ M_RGB_TO_XYZ.T
    xyz_scaled = xyz / D65_WHITE

    epsilon = 216.0 / 24389.0
    kappa = 24389.0 / 27.0

    f = np.where(
        xyz_scaled > epsilon,
        np.cbrt(xyz_scaled),
        (kappa * xyz_scaled + 16.0) / 116.0,
    )

    L = 116.0 * f[:, 1] - 16.0
    a = 500.0 * (f[:, 0] - f[:, 1])
    b = 200.0 * (f[:, 1] - f[:, 2])

    lab = np.stack([L, a, b], axis=-1)
    return lab[0] if single else lab


def lab_to_rgb(lab: np.ndarray) -> np.ndarray:
    """Converte coordenadas CIELAB (L*, a*, b*) de volta para sRGB [0, 1]."""
    arr = np.asarray(lab, dtype=np.float64)
    single = arr.ndim == 1
    if single:
        arr = arr[np.newaxis, :]

    L, a, b = arr[:, 0], arr[:, 1], arr[:, 2]
    fy = (L + 16.0) / 116.0
    fx = (a / 500.0) + fy
    fz = fy - (b / 200.0)

    epsilon = 216.0 / 24389.0
    kappa = 24389.0 / 27.0

    xr = np.where(fx ** 3 > epsilon, fx ** 3, (116.0 * fx - 16.0) / kappa)
    yr = np.where(L > kappa * epsilon, ((L + 16.0) / 116.0) ** 3, L / kappa)
    zr = np.where(fz ** 3 > epsilon, fz ** 3, (116.0 * fz - 16.0) / kappa)

    xyz = np.stack([xr, yr, zr], axis=-1) * D65_WHITE
    lin = xyz @ M_XYZ_TO_RGB.T
    srgb = linear_to_srgb(lin)
    return srgb[0] if single else srgb
