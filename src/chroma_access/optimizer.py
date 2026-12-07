"""Otimizador automatico de paletas no espaco CIELAB para acessibilidade WCAG 2.2."""

from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .color_spaces import hex_to_rgb, rgb_to_hex, rgb_to_lab, lab_to_rgb
from .simulation import CVDType, simulate_cvd_rgb
from .metrics import contrast_ratio, ciede2000


@dataclass
class OptimizationReport:
    """Relatorio comparativo antes e depois da otimizacao da paleta."""
    original_palette: list[str]
    optimized_palette: list[str]
    min_delta_e_before: float
    min_delta_e_after: float
    min_cr_before: float
    min_cr_after: float
    iterations: int


def _evaluate_candidate(rgbs: list[np.ndarray]) -> tuple[float, float]:
    """Retorna (menor Delta E 00, menor Razao de Contraste) considerando todos os cenarios CVD."""
    min_de = float("inf")
    min_cr = float("inf")
    n = len(rgbs)

    for cvd in CVDType:
        sim_rgbs = [simulate_cvd_rgb(rgb, cvd) for rgb in rgbs]
        sim_labs = [rgb_to_lab(srgb) for srgb in sim_rgbs]
        for i in range(n):
            for j in range(i + 1, n):
                de = ciede2000(sim_labs[i], sim_labs[j])
                cr = contrast_ratio(sim_rgbs[i], sim_rgbs[j])
                if de < min_de:
                    min_de = de
                if cr < min_cr:
                    min_cr = cr

    return min_de, min_cr


def optimize_palette(
    hex_colors: list[str],
    target_delta_e: float = 20.0,
    target_cr: float = 3.0,
    max_iter: int = 250,
    seed: int = 42,
) -> OptimizationReport:
    """
    Otimiza uma paleta de cores ajustando luminosidade (L*) e cromaticidade (a*, b*)
    no espaco CIELAB para maximizar a separacao perceptual e contraste sob dicromacia.
    """
    if len(hex_colors) < 2:
        raise ValueError("A paleta precisa conter pelo menos 2 cores.")

    rng = np.random.default_rng(seed)
    orig_rgbs = [hex_to_rgb(h) for h in hex_colors]
    min_de_before, min_cr_before = _evaluate_candidate(orig_rgbs)

    # Ordena indices por luminosidade inicial para distribuir escada de luminancia L*
    orig_labs = [rgb_to_lab(rgb) for rgb in orig_rgbs]
    n = len(orig_labs)
    order = np.argsort([lab[0] for lab in orig_labs])

    # Inicializacao guiada: espalha L* entre 15 e 92 preservando o matiz original
    current_labs = [lab.copy() for lab in orig_labs]
    l_targets = np.linspace(14.0, 93.0, n)
    for rank, idx in enumerate(order):
        current_labs[idx][0] = l_targets[rank]

    best_rgbs = [lab_to_rgb(lab) for lab in current_labs]
    best_de, best_cr = _evaluate_candidate(best_rgbs)

    def score_fn(de: float, cr: float) -> float:
        penalty_de = max(0.0, target_delta_e - de) * 10.0
        penalty_cr = max(0.0, target_cr - cr) * 25.0
        return de + 3.0 * cr - penalty_de - penalty_cr

    best_score = score_fn(best_de, best_cr)
    steps_used = 0

    for step in range(1, max_iter + 1):
        steps_used = step
        if best_de >= target_delta_e and best_cr >= target_cr and step > 40:
            break

        candidate_labs = [lab.copy() for lab in current_labs]
        idx = int(rng.integers(0, n))

        # Perturbacao controlada em L*, a*, b* mantendo fidelidade ao matiz original
        delta_l = rng.normal(0.0, 6.0)
        delta_a = rng.normal(0.0, 8.0)
        delta_b = rng.normal(0.0, 8.0)

        candidate_labs[idx][0] = np.clip(candidate_labs[idx][0] + delta_l, 8.0, 96.0)
        candidate_labs[idx][1] = np.clip(candidate_labs[idx][1] + delta_a, -100.0, 100.0)
        candidate_labs[idx][2] = np.clip(candidate_labs[idx][2] + delta_b, -100.0, 100.0)

        cand_rgbs = [lab_to_rgb(lab) for lab in candidate_labs]
        cand_de, cand_cr = _evaluate_candidate(cand_rgbs)
        cand_score = score_fn(cand_de, cand_cr)

        if cand_score >= best_score:
            current_labs = candidate_labs
            best_rgbs = cand_rgbs
            best_de = cand_de
            best_cr = cand_cr
            best_score = cand_score

    optimized_hex = [rgb_to_hex(rgb) for rgb in best_rgbs]
    return OptimizationReport(
        original_palette=[rgb_to_hex(rgb) for rgb in orig_rgbs],
        optimized_palette=optimized_hex,
        min_delta_e_before=round(min_de_before, 2),
        min_delta_e_after=round(best_de, 2),
        min_cr_before=round(min_cr_before, 2),
        min_cr_after=round(best_cr, 2),
        iterations=steps_used,
    )
