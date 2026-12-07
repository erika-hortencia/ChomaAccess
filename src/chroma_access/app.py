"""Interface Web Acessivel (Streamlit) do prototipo ChromaAccess."""

from __future__ import annotations
import io
import pandas as pd
from PIL import Image
import streamlit as st

from chroma_access.simulation import CVDType, simulate_cvd_hex, simulate_cvd_image
from chroma_access.metrics import audit_palette
from chroma_access.optimizer import optimize_palette
from chroma_access.experiments import BENCHMARK_PALETTES, run_benchmark_suite, export_article_figures

st.set_page_config(
    page_title="ChromaAccess | Acessibilidade Cromatica WCAG 2.2",
    page_icon="🎨",
    layout="wide",
)


def render_color_strip(hex_list: list[str], title: str) -> None:
    """Renderiza faixa visual de cores com codigo HEX e borda de alto contraste."""
    st.markdown(f"**{title}**")
    cols = st.columns(len(hex_list))
    for col, hex_c in zip(cols, hex_list):
        with col:
            st.markdown(
                f"""
                <div style="
                    background-color: {hex_c};
                    border: 2px solid #111111;
                    border-radius: 6px;
                    height: 64px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin-bottom: 4px;
                ">
                    <span style="
                        background-color: rgba(255,255,255,0.92);
                        color: #111111;
                        font-family: monospace;
                        font-weight: bold;
                        padding: 2px 6px;
                        border-radius: 4px;
                        font-size: 0.85rem;
                    ">{hex_c}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def main() -> None:
    st.title("ChromaAccess — Simulador de Discromatopsia e Otimizador WCAG 2.2")
    st.caption(
        "Prototipo de Tecnologia Assistiva e Acessibilidade Digital | "
        "GCETENS851 - Projeto Algoritmo II (UFRB)"
    )

    tab_palette, tab_image, tab_bench = st.tabs([
        "1. Auditoria e Otimizacao de Paletas",
        "2. Simulador de Graficos e Interfaces",
        "3. Experimentos e Exportacao",
    ])

    # -------------------------------------------------------------------------
    # ABA 1: AUDITORIA E OTIMIZACAO DE PALETAS
    # -------------------------------------------------------------------------
    with tab_palette:
        st.subheader("Configuracao da Paleta de Entrada")
        col_preset, col_num = st.columns([2, 1])

        with col_preset:
            preset_choice = st.selectbox(
                "Carregar paleta de exemplo ou personalizar:",
                ["Personalizada"] + list(BENCHMARK_PALETTES.keys()),
            )

        if preset_choice != "Personalizada":
            default_colors = BENCHMARK_PALETTES[preset_choice]
        else:
            default_colors = ["#D32F2F", "#388E3C", "#1976D2", "#FBC02D"]

        with col_num:
            num_colors = st.number_input(
                "Quantidade de cores:",
                min_value=2,
                max_value=8,
                value=len(default_colors),
                step=1,
            )

        color_cols = st.columns(int(num_colors))
        selected_palette: list[str] = []
        for idx in range(int(num_colors)):
            initial_hex = default_colors[idx] if idx < len(default_colors) else "#6C757D"
            with color_cols[idx]:
                picked = st.color_picker(f"Cor {idx + 1}", value=initial_hex, key=f"cp_{idx}")
                selected_palette.append(picked.upper())

        st.divider()
        st.subheader("Simulacao Fisiologica de Dicromacia (Machado et al., 2009)")
        for cvd in CVDType:
            sim_hexes = [simulate_cvd_hex(c, cvd) for c in selected_palette]
            render_color_strip(sim_hexes, cvd.value)

        st.divider()
        col_aud, col_opt = st.columns([1.3, 1.0])

        with col_aud:
            st.subheader("Auditoria de Contraste (WCAG 2.2) e Distancia Perceptual (Delta E 00)")
            audits = audit_palette(selected_palette)
            df_audit = pd.DataFrame([
                {
                    "Cenario Visual": a.cvd_type.value.split(" (")[0],
                    "Par": f"Cor {a.index_a + 1} vs Cor {a.index_b + 1}",
                    "Contraste WCAG": f"{a.contrast_ratio:.2f}:1",
                    "Nivel WCAG 2.2": a.wcag_status,
                    "Delta E 00": a.delta_e_00,
                    "Status": "Aprovado" if a.is_distinguishable else "Conflito Cromático",
                }
                for a in audits
            ])
            st.dataframe(df_audit, use_container_width=True, hide_index=True)

        with col_opt:
            st.subheader("Otimizacao Automatica CIELAB")
            st.write(
                "Ajusta luminosidade ($L^*$) e croma ($a^*, b^*$) para garantir separacao "
                "perceptual ($\Delta E_{00} \ge 20$) e contraste ($CR \ge 3{,}0:1$) em todos os cenarios."
            )
            if st.button("Otimizar Paleta Automaticamente", type="primary"):
                report = optimize_palette(selected_palette)
                render_color_strip(report.optimized_palette, "Paleta Otimizada Sugerida")

                m1, m2 = st.columns(2)
                m1.metric(
                    "Menor Delta E 00",
                    f"{report.min_delta_e_after:.2f}",
                    delta=f"{report.min_delta_e_after - report.min_delta_e_before:+.2f}",
                )
                m2.metric(
                    "Menor Contraste WCAG",
                    f"{report.min_cr_after:.2f}:1",
                    delta=f"{report.min_cr_after - report.min_cr_before:+.2f}",
                )

                st.markdown("**Simulacao da Paleta Otimizada:**")
                for cvd in [CVDType.PROTANOPIA, CVDType.DEUTERANOPIA, CVDType.TRITANOPIA]:
                    sim_opt = [simulate_cvd_hex(c, cvd) for c in report.optimized_palette]
                    render_color_strip(sim_opt, cvd.value)

    # -------------------------------------------------------------------------
    # ABA 2: SIMULADOR DE GRAFICOS E INTERFACES
    # -------------------------------------------------------------------------
    with tab_image:
        st.subheader("Inspecao Visual de Graficos Cientificos e Telas")
        uploaded = st.file_uploader(
            "Envie uma imagem (PNG ou JPG) de grafico ou interface web:",
            type=["png", "jpg", "jpeg"],
        )
        severity = st.slider("Severidade da deficiencia cromatica:", 0.0, 1.0, 1.0, 0.1)

        if uploaded is not None:
            img = Image.open(uploaded)
            c1, c2 = st.columns(2)
            c3, c4 = st.columns(2)

            panels = [
                (c1, CVDType.NORMAL),
                (c2, CVDType.PROTANOPIA),
                (c3, CVDType.DEUTERANOPIA),
                (c4, CVDType.TRITANOPIA),
            ]
            for panel_col, cvd in panels:
                with panel_col:
                    sim_img = simulate_cvd_image(img, cvd, severity=severity)
                    st.image(sim_img, caption=cvd.value, use_container_width=True)

                    buf = io.BytesIO()
                    sim_img.save(buf, format="PNG")
                    st.download_button(
                        label=f"Baixar PNG ({cvd.value.split(' (')[0]})",
                        data=buf.getvalue(),
                        file_name=f"simulacao_{cvd.name.lower()}.png",
                        mime="image/png",
                        key=f"dl_{cvd.name}",
                    )
        else:
            st.info("Faca upload de um grafico ou captura de tela para comparar os 4 cenarios visuais.")

    # -------------------------------------------------------------------------
    # ABA 3: EXPERIMENTOS E EXPORTACAO
    # -------------------------------------------------------------------------
    with tab_bench:
        st.subheader("Resultados Experimentais para o Artigo (ENMC 2026)")
        df_bench = run_benchmark_suite()
        st.dataframe(df_bench, use_container_width=True, hide_index=True)

        if st.button("Gerar Figuras (300 dpi) e Tabela CSV na pasta outputs/"):
            paths = export_article_figures("outputs")
            df_bench.to_csv("outputs/resultados_benchmark.csv", index=False)
            st.success(
                f"Arquivos gerados com sucesso: {', '.join(p.name for p in paths)} e resultados_benchmark.csv"
            )
            for p in paths:
                st.image(str(p), caption=p.name, use_container_width=True)


if __name__ == "__main__":
    main()
