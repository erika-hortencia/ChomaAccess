# ChromaAccess — Simulador Computacional de Discromatopsia e Otimizador de Paletas Acessíveis (WCAG 2.2)

Prototipo computacional desenvolvido no âmbito do componente curricular **GCETENS851 – Projeto Algoritmo II** (Bacharelado em Sistemas de Informação — CETENS/UFRB), articulando **modelagem computacional**, **Tecnologia Assistiva** e **acessibilidade digital** conforme as diretrizes **W3C WCAG 2.2**.

---

## 1. Visão Geral e Problema Abordado

Interfaces digitais e gráficos científicos frequentemente dependem exclusivamente da diferenciação cromática para comunicar estados, categorias ou séries de dados. Indivíduos com discromatopsia (**protanopia**, **deuteranopia** e **tritanopia**) sofrem perda severa de contraste perceptual entre determinados pares de cores, comprometendo a autonomia e o acesso à informação.

O **ChromaAccess** oferece:
1. **Simulação Fisiológica de Dicromacia:** Transformação linear no espaço RGB baseada nas matrizes psicofísicas de *Machado, Oliveira & Fernandes (2009)*.
2. **Auditoria Normativa WCAG 2.2 e Métrica Perceptual CIEDE2000 ($\Delta E_{00}$):** Avaliação quantitativa de luminância relativa, razão de contraste e distância perceptual entre todos os pares de cores da paleta.
3. **Otimização Automática no Espaço CIELAB:** Ajuste iterativo de luminosidade ($L^*$) e cromaticidade ($a^*, b^*$) para eliminar colisões cromáticas sob dicromacia.
4. **Inspeção Visual de Gráficos e Interfaces:** Simulação lado a lado de imagens (`PNG`/`JPG`) nos quatro cenários visuais.

---

## 2. Arquitetura Modular do Projeto

```text
chroma_access/
├── pyproject.toml                  # Metadados e empacotamento Python
├── requirements.txt                # Dependências do projeto
├── README.md                       # Documentação técnica
├── outputs/                        # Figuras (300 dpi) e tabelas CSV exportadas para o artigo
├── src/
│   └── chroma_access/
│       ├── __init__.py             # Interface pública do pacote
│       ├── color_spaces.py         # Conversões HEX <-> sRGB <-> RGB Linear <-> XYZ <-> CIELAB
│       ├── simulation.py           # Matrizes fisiológicas de Protanopia, Deuteranopia e Tritanopia
│       ├── metrics.py              # Luminância relativa, Razão de Contraste WCAG 2.2 e CIEDE2000
│       ├── optimizer.py            # Otimização estocástica guiada por luminosidade no espaço CIELAB
│       ├── experiments.py          # Suite de benchmarks e geração de gráficos em 300 dpi
│       └── app.py                  # Aplicação web interativa acessível (Streamlit)
└── tests/
    └── test_chroma_access.py       # Testes unitários automatizados (pytest)
```

---

## 3. Instalação e Execução Local

### Pré-requisitos
- Python 3.9 ou superior

### Passo a passo

```bash
# 1. Crie e ative um ambiente virtual
python3 -m venv .venv
source .venv/bin/activate  # macOS / Linux

# 2. Instale as dependências e o pacote em modo editável
pip install -r requirements.txt
pip install -e .

# 3. Execute os testes unitários para validar o modelo matemático
pytest -v

# 4. Inicie a aplicação web interativa
streamlit run src/chroma_access/app.py
```

---

## 4. Geração de Resultados

Na aba **"3. Experimentos e Exportacao"** da aplicação web — ou executando diretamente via terminal:

```bash
python3 -c "from chroma_access.experiments import export_article_figures; print(export_article_figures())"
```

O sistema exporta automaticamente para `outputs/` figuras em **300 dpi** (`fig_simulacao_paletas.png` e `fig_comparativo_delta_e.png`) e a tabela `resultados_benchmark.csv` pronta para inserção no template LaTeX do evento.

---

## 5. Referências Científicas Principais

- **Machado, G. M., Oliveira, M. M., & Fernandes, L. A. (2009).** *A Physiologically-based Model for Simulation of Color Vision Deficiency*. IEEE Transactions on Visualization and Computer Graphics, 15(6), 1291–1298.
- **Sharma, G., Wu, W., & Dalal, E. N. (2005).** *The CIEDE2000 Color-Difference Formula: Implementation Notes, Supplementary Test Data, and Mathematical Observations*. Color Research & Application, 30(1), 21–30.
- **W3C (2023).** *Web Content Accessibility Guidelines (WCAG) 2.2*. World Wide Web Consortium.
