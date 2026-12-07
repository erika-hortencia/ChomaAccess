"""Suite de experimentos quantitativos e geracao de figuras (300 dpi) para o artigo ENMC 2026."""

from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from .color_spaces import hex_to_rgb
from .simulation import CVDType, simulate_cvd_hex
from .metrics import audit_palette
from .optimizer import optimize_palette

BENCHMARK_PALETTES: dict[str, list[str]] = {
    "Semaforo Classico (UI Status)": ["#D32F2F", "#388E3C", "#FBC02D", "#1976D2"],
    "Pastel Dashboard (Baixo Contraste)": ["#F4A261", "#E9C46A", "#A8DADC", "#B5E48C"],
    "Arco-Iris Cientifico (Jet/Rainbow)": ["#E63946", "#2A9D8F", "#8AC926", "#FFCA3A"],
}


def run_benchmark_suite() -> pd.DataFrame:
    """Executa auditoria antes e depois da otimizacao para as paletas de referencia."""
    rows = []
    for name, palette in BENCHMARK_PALETTES.items():
        report = optimize_palette(palette)
        audits_before = audit_palette(palette)
        audits_after = audit_palette(report.optimized_palette)

        pass_rate_before = 100.0 * sum(a.is_distinguishable for a in audits_before) / len(audits_before)
        pass_rate_after = 100.0 * sum(a.is_distinguishable for a in audits_after) / len(audits_after)

        rows.append({
            "Paleta": name,
            "Cores Originais": ", ".join(report.original_palette),
            "Cores Otimizadas": ", ".join(report.optimized_palette),
            "Min DeltaE00 (Antes)": report.min_delta_e_before,
            "Min DeltaE00 (Depois)": report.min_delta_e_after,
            "Min Contraste WCAG (Antes)": report.min_cr_before,
            "Min Contraste WCAG (Depois)": report.min_cr_after,
            "Pares Aprovados Antes (%)": round(pass_rate_before, 1),
            "Pares Aprovados Depois (%)": round(pass_rate_after, 1),
        })
    return pd.DataFrame(rows)


def export_article_figures(output_dir: str | Path = "outputs") -> list[Path]:
    """Gera graficos em alta resolucao (300 dpi) prontos para inclusao no template LaTeX ENMC 2026."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    saved_files: list[Path] = []

    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 10,
        "axes.titlesize": 11,
    })

    # Figura 1: Comparacao visual de simulacao de dicromacia (Antes vs Depois)
    sample_name = "Semaforo Classico (UI Status)"
    orig_palette = BENCHMARK_PALETTES[sample_name]
    opt_report = optimize_palette(orig_palette)
    opt_palette = opt_report.optimized_palette

    cvd_list = list(CVDType)
    fig, axes = plt.subplots(len(cvd_list), 2, figsize=(8.5, 5.2), dpi=300)

    for row_idx, cvd in enumerate(cvd_list):
        sim_orig = [simulate_cvd_hex(c, cvd) for c in orig_palette]
        sim_opt = [simulate_cvd_hex(c, cvd) for c in opt_palette]

        for col_idx, (pal, title_prefix) in enumerate([(sim_orig, "Original"), (sim_opt, "Otimizada")]):
            ax = axes[row_idx, col_idx]
            for k, hex_c in enumerate(pal):
                ax.add_patch(plt.Rectangle((k, 0), 1, 1, color=hex_to_rgb(hex_c)))
                lum_text = "white" if np.mean(hex_to_rgb(hex_c)) < 0.5 else "black"
                ax.text(k + 0.5, 0.5, hex_c, ha="center", va="center", color=lum_text, fontsize=8, fontweight="bold")
            ax.set_xlim(0, len(pal))
            ax.set_ylim(0, 1)
            ax.set_xticks([])
            ax.set_yticks([])
            if row_idx == 0:
                ax.set_title(f"Paleta {title_prefix}", fontweight="bold")
            if col_idx == 0:
                short_label = cvd.value.split(" (")[0]
                ax.set_ylabel(short_label, fontsize=9, fontweight="bold")

    plt.tight_layout()
    fig1_path = out_path / "fig_simulacao_paletas.png"
    fig.savefig(fig1_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(fig1_path)

    # Figura 2: Comparativo quantitativo de Delta E 00 minimo antes vs depois
    df = run_benchmark_suite()
    fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=300)
    x = np.arange(len(df))
    width = 0.35

    bars1 = ax.bar(x - width / 2, df["Min DeltaE00 (Antes)"], width, label="Original", color="#8D99AE", edgecolor="black")
    bars2 = ax.bar(x + width / 2, df["Min DeltaE00 (Depois)"], width, label="Otimizada (ChromaAccess)", color="#1D3557", edgecolor="black")

    ax.axhline(15.0, color="#D62828", linestyle="--", linewidth=1.2, label="Limiar Minimo Perceptual (Delta E00 = 15)")
    ax.set_ylabel("Distancia Perceptual Minima (Delta E00)")
    ax.set_xticks(x)
    ax.set_xticklabels(["Semaforo UI", "Pastel Dashboard", "Arco-Iris Cientifico"])
    ax.set_ylim(0, max(df["Min DeltaE00 (Depois)"]) * 1.25)
    ax.legend(frameon=True)
    ax.grid(axis="y", linestyle=":", alpha=0.6)

    for bar in bars1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f"{h:.1f}", ha="center", va="bottom", fontsize=8)
    for bar in bars2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.6, f"{h:.1f}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    plt.tight_layout()
    fig2_path = out_path / "fig_comparativo_delta_e.png"
    fig.savefig(fig2_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    saved_files.append(fig2_path)

    return saved_files
