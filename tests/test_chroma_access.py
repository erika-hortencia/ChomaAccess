"""Testes unitarios automatizados para conversao de cores, simulacao, metricas e otimizacao."""

import numpy as np
from chroma_access.color_spaces import hex_to_rgb, rgb_to_hex, rgb_to_lab, lab_to_rgb
from chroma_access.simulation import CVDType, simulate_cvd_hex
from chroma_access.metrics import relative_luminance, contrast_ratio, ciede2000, audit_palette
from chroma_access.optimizer import optimize_palette


def test_hex_rgb_roundtrip():
    for code in ["#000000", "#FFFFFF", "#D32F2F", "#1976D2", "#388E3C"]:
        rgb = hex_to_rgb(code)
        assert rgb_to_hex(rgb) == code


def test_lab_roundtrip():
    rgb = hex_to_rgb("#2A9D8F")
    lab = rgb_to_lab(rgb)
    recovered = lab_to_rgb(lab)
    assert np.allclose(rgb, recovered, atol=1e-3)


def test_wcag_contrast_extremes():
    black = hex_to_rgb("#000000")
    white = hex_to_rgb("#FFFFFF")
    assert np.isclose(relative_luminance(black), 0.0)
    assert np.isclose(relative_luminance(white), 1.0)
    assert np.isclose(contrast_ratio(black, white), 21.0, atol=0.05)


def test_ciede2000_identity():
    lab = rgb_to_lab(hex_to_rgb("#E63946"))
    assert np.isclose(ciede2000(lab, lab), 0.0, atol=1e-6)


def test_cvd_simulation_reduces_red_green_distance():
    red = "#D32F2F"
    green = "#388E3C"
    de_normal = ciede2000(rgb_to_lab(hex_to_rgb(red)), rgb_to_lab(hex_to_rgb(green)))

    sim_red = simulate_cvd_hex(red, CVDType.DEUTERANOPIA)
    sim_green = simulate_cvd_hex(green, CVDType.DEUTERANOPIA)
    de_deutan = ciede2000(rgb_to_lab(hex_to_rgb(sim_red)), rgb_to_lab(hex_to_rgb(sim_green)))

    assert de_deutan < de_normal


def test_optimizer_improves_problematic_palette():
    problematic = ["#D32F2F", "#388E3C", "#FBC02D"]
    report = optimize_palette(problematic)
    assert report.min_delta_e_after > report.min_delta_e_before
    assert report.min_cr_after >= 3.0
    audits = audit_palette(report.optimized_palette)
    assert all(a.is_distinguishable for a in audits)
