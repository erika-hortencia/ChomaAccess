"""ChromaAccess: Modelagem computacional de dicromacia e acessibilidade cromatica (WCAG 2.2)."""

from .color_spaces import hex_to_rgb, rgb_to_hex, srgb_to_linear, linear_to_srgb, rgb_to_lab, lab_to_rgb
from .simulation import CVDType, simulate_cvd_rgb, simulate_cvd_hex, simulate_cvd_image
from .metrics import relative_luminance, contrast_ratio, wcag_level, ciede2000, audit_palette
from .optimizer import optimize_palette
from .experiments import BENCHMARK_PALETTES, run_benchmark_suite, export_article_figures

__all__ = [
    "CVDType",
    "hex_to_rgb",
    "rgb_to_hex",
    "srgb_to_linear",
    "linear_to_srgb",
    "rgb_to_lab",
    "lab_to_rgb",
    "simulate_cvd_rgb",
    "simulate_cvd_hex",
    "simulate_cvd_image",
    "relative_luminance",
    "contrast_ratio",
    "wcag_level",
    "ciede2000",
    "audit_palette",
    "optimize_palette",
    "BENCHMARK_PALETTES",
    "run_benchmark_suite",
    "export_article_figures",
]
