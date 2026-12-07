"""Modelo fisiologico de simulacao de dicromacia (Machado, Oliveira & Fernandes, 2009)."""

from __future__ import annotations
from enum import Enum
import numpy as np
from PIL import Image
from .color_spaces import hex_to_rgb, rgb_to_hex, srgb_to_linear, linear_to_srgb


class CVDType(str, Enum):
    """Tipos de deficiencia na visao de cores (Color Vision Deficiency - CVD)."""
    NORMAL = "Tricromacia Normal"
    PROTANOPIA = "Protanopia (Ausencia Cone L)"
    DEUTERANOPIA = "Deuteranopia (Ausencia Cone M)"
    TRITANOPIA = "Tritanopia (Ausencia Cone S)"


# Matrizes de transformacao fisiologica no espaco RGB linear (severidade = 1.0)
# Referencia: Machado, G. M., Oliveira, M. M., & Fernandes, L. A. (2009). IEEE TVCG.
CVD_MATRICES: dict[CVDType, np.ndarray] = {
    CVDType.NORMAL: np.eye(3, dtype=np.float64),
    CVDType.PROTANOPIA: np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281,  0.099216],
        [-0.003882, -0.048116, 1.051998],
    ], dtype=np.float64),
    CVDType.DEUTERANOPIA: np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501,  0.047413],
        [-0.011820, 0.042940,  0.968881],
    ], dtype=np.float64),
    CVDType.TRITANOPIA: np.array([
        [1.255528, -0.076749, -0.178779],
        [-0.078411, 0.930809,  0.147602],
        [0.004733,  0.691367,  0.303900],
    ], dtype=np.float64),
}


def get_simulation_matrix(cvd_type: CVDType, severity: float = 1.0) -> np.ndarray:
    """Retorna matriz interpolada entre visao normal (0.0) e dicromacia total (1.0)."""
    sev = float(np.clip(severity, 0.0, 1.0))
    return (1.0 - sev) * np.eye(3, dtype=np.float64) + sev * CVD_MATRICES[cvd_type]


def simulate_cvd_rgb(srgb: np.ndarray, cvd_type: CVDType, severity: float = 1.0) -> np.ndarray:
    """Simula a percepcao cromatica para um vetor ou lote de pixels sRGB [0, 1]."""
    if cvd_type == CVDType.NORMAL or severity <= 0.0:
        return np.clip(np.asarray(srgb, dtype=np.float64), 0.0, 1.0)

    lin = srgb_to_linear(srgb)
    mat = get_simulation_matrix(cvd_type, severity)
    sim_lin = lin @ mat.T
    return linear_to_srgb(sim_lin)


def simulate_cvd_hex(hex_color: str, cvd_type: CVDType, severity: float = 1.0) -> str:
    """Simula a percepcao de um codigo HEX e retorna o HEX correspondente."""
    rgb = hex_to_rgb(hex_color)
    sim_rgb = simulate_cvd_rgb(rgb, cvd_type, severity)
    return rgb_to_hex(sim_rgb)


def simulate_cvd_image(image: Image.Image, cvd_type: CVDType, severity: float = 1.0) -> Image.Image:
    """Aplica a simulacao de discromatopsia a uma imagem PIL mantendo o canal alfa."""
    rgba = image.convert("RGBA")
    arr = np.asarray(rgba, dtype=np.float64) / 255.0
    rgb = arr[..., :3]
    alpha = arr[..., 3:4]

    h, w, _ = rgb.shape
    flat_rgb = rgb.reshape(-1, 3)
    sim_flat = simulate_cvd_rgb(flat_rgb, cvd_type, severity)
    sim_rgb = sim_flat.reshape(h, w, 3)

    out = np.concatenate([sim_rgb, alpha], axis=-1)
    out_uint8 = np.clip(np.round(out * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(out_uint8, mode="RGBA")
