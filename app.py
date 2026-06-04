# =============================================================================
# INSTRUCCIONES DE INSTALACIÓN Y USO
# =============================================================================
#
# PASO 1 — Inicializar el repositorio Git local:
#   git init
#   git add .
#   git commit -m "feat: initial commit - supply chain app"
#
# PASO 2 — Instalar dependencias:
#   pip install streamlit pandas openpyxl
#
# PASO 3 — Ejecutar localmente:
#   streamlit run app.py
#   (La app abre en http://localhost:8501)
#
# PASO 4 — Subir a GitHub:
#   git remote add origin https://github.com/TU_USUARIO/TU_REPO.git
#   git branch -M main
#   git push -u origin main
#   (Para versiones futuras: git add . && git commit -m "mensaje" && git push)
#
# =============================================================================

import streamlit as st
import pandas as pd
import re
import io
import difflib
from collections import Counter

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURACIÓN GLOBAL DE LA PÁGINA
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Supply Chain Intelligence Suite",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS personalizado corporativo
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'IBM Plex Sans', sans-serif;
    }
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #8b949e !important;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }
    /* Tarjetas de métricas */
    [data-testid="stMetric"] {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 1rem 1.25rem;
    }
    [data-testid="stMetricLabel"] { color: #8b949e !important; font-size: 0.75rem !important; text-transform: uppercase; letter-spacing: 0.06em; }
    [data-testid="stMetricValue"] { color: #58a6ff !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 1.6rem !important; }
    /* Winner card */
    .winner-card {
        background: linear-gradient(135deg, #0d2137 0%, #0d3b1f 100%);
        border: 1px solid #3fb950;
        border-radius: 10px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
    }
    .winner-card h2 { color: #3fb950; font-family: 'IBM Plex Mono', monospace; margin: 0 0 0.25rem 0; font-size: 1.1rem; letter-spacing: 0.05em; }
    .winner-card h1 { color: #ffffff; font-size: 2rem; margin: 0 0 0.5rem 0; }
    .winner-card p { color: #8b949e; font-size: 0.85rem; margin: 0; }
    /* Headers de sección */
    .section-header {
        border-left: 3px solid #58a6ff;
        padding-left: 0.75rem;
        margin-bottom: 1.25rem;
        margin-top: 1.5rem;
    }
    .section-header h3 { color: #f0f6fc; margin: 0; font-size: 1rem; font-weight: 600; letter-spacing: 0.02em; }
    .section-header p { color: #8b949e; margin: 0.2rem 0 0 0; font-size: 0.8rem; }
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { gap: 0; border-bottom: 1px solid #30363d; }
    .stTabs [data-baseweb="tab"] { background: transparent; color: #8b949e; border-radius: 0; padding: 0.6rem 1.25rem; font-size: 0.85rem; }
    .stTabs [aria-selected="true"] { color: #58a6ff !important; border-bottom: 2px solid #58a6ff; background: transparent !important; }
    /* Sliders */
    .stSlider [data-testid="stTickBar"] { color: #30363d; }
    /* Botones */
    .stDownloadButton > button, .stButton > button {
        background: #21262d;
        color: #58a6ff;
        border: 1px solid #30363d;
        border-radius: 6px;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.8rem;
        letter-spacing: 0.04em;
        transition: all 0.2s;
    }
    .stDownloadButton > button:hover, .stButton > button:hover {
        background: #30363d;
        border-color: #58a6ff;
    }
    /* Info boxes */
    .stInfo { background: #0d2137; border-left-color: #58a6ff; }
    .stWarning { background: #1f1a00; border-left-color: #d29922; }
    .stSuccess { background: #0d2110; border-left-color: #3fb950; }
    /* Dataframe */
    [data-testid="stDataFrame"] { border: 1px solid #30363d; border-radius: 6px; }
    /* Text inputs */
    .stTextInput input, .stTextArea textarea {
        background: #0d1117 !important;
        border: 1px solid #30363d !important;
        color: #c9d1d9 !important;
        border-radius: 6px !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #58a6ff !important;
        box-shadow: 0 0 0 2px rgba(88,166,255,0.15) !important;
    }
    /* Score badges */
    .badge-high { color: #3fb950; font-weight: 700; font-family: 'IBM Plex Mono', monospace; }
    .badge-mid  { color: #d29922; font-weight: 700; font-family: 'IBM Plex Mono', monospace; }
    .badge-low  { color: #f85149; font-weight: 700; font-family: 'IBM Plex Mono', monospace; }
    /* Logo area */
    .brand-header { display: flex; align-items: center; gap: 0.75rem; padding: 1rem 0 1.5rem 0; border-bottom: 1px solid #30363d; margin-bottom: 1.5rem; }
    .brand-icon { font-size: 1.5rem; }
    .brand-name { font-family: 'IBM Plex Mono', monospace; font-size: 0.9rem; color: #58a6ff; font-weight: 600; letter-spacing: 0.05em; line-height: 1.2; }
    .brand-sub { font-size: 0.65rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.1em; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# DATOS MOCK — MÓDULO 1
# ─────────────────────────────────────────────────────────────────────────────
MOCK_REQUERIMIENTOS = pd.DataFrame({
    "SKU/Especificación Buscada": [
        "Massage Gun 4 heads 2400rpm",
        "Foam Roller EVA 90cm",
        "Resistance Bands Set 5 levels latex",
        "Jump Rope Speed Cable aluminum",
        "Yoga Mat TPE 6mm non-slip",
        "Pull Up Bar doorframe steel",
        "Ankle Weights 2kg pair neoprene",
    ],
    "Categoría": [
        "Recuperación Muscular",
        "Recuperación Muscular",
        "Entrenamiento de Fuerza",
        "Cardio",
        "Yoga / Pilates",
        "Fuerza / Calistenia",
        "Pesas / Accesorios",
    ],
})

MOCK_CATALOGO = pd.DataFrame({
    "Model Number": [
        "MG-PRO-X1", "MG-LITE-V2", "FR-90-BLK", "FR-60-GRN",
        "RB-5SET-LAT", "RB-3SET-TPE", "JR-SPD-ALU", "JR-BASIC-PVC",
        "YM-TPE-6MM", "YM-NBR-8MM", "PUB-STL-DW", "AW-NEO-2KG",
        "AW-NEO-1KG", "AB-WHEEL-STL",
    ],
    "Product Name": [
        "Pro Massage Gun 4 Heads", "Lite Percussion Massager", "EVA Foam Roller 90cm",
        "EVA Foam Roller 60cm Green", "Latex Resistance Bands 5pcs", "TPE Resistance Bands 3pcs",
        "Speed Jump Rope Aluminum Handle", "Basic Jump Rope PVC", "TPE Yoga Mat 6mm",
        "NBR Yoga Mat 8mm", "Pull Up Bar Door Frame Steel", "Neoprene Ankle Weights 2kg",
        "Neoprene Ankle Weights 1kg", "Ab Wheel Steel Core",
    ],
    "Specs/Highlights": [
        "Brushless motor 2400rpm, 4 attachment heads, rechargeable 2600mAh, 3 speed levels",
        "Percussion massager 1800rpm, 2 heads, USB-C charge",
        "EVA foam roller 90cm length, black, high density, exercise recovery",
        "EVA foam roller 60cm green medium density physical therapy",
        "Natural latex resistance bands 5 levels light medium heavy x-heavy xx-heavy loop bands",
        "TPE resistance bands 3 levels eco-friendly",
        "Speed jump rope aluminum alloy handles, steel cable, ball bearing, adjustable length",
        "Basic jump rope PVC cord plastic handle",
        "TPE non-slip yoga mat 6mm thickness, double-sided texture, eco-friendly",
        "NBR yoga mat 8mm thick high cushion",
        "Pull up bar door frame mount, steel tube, no screws, 100kg max load, foam grip",
        "Neoprene ankle weights 2kg per pair, adjustable strap, gym fitness walking",
        "Neoprene ankle weights 1kg pair",
        "Ab wheel steel core, non-slip rubber, knee pad included",
    ],
})


# ─────────────────────────────────────────────────────────────────────────────
# DATOS MOCK — MÓDULO 2
# ─────────────────────────────────────────────────────────────────────────────
MOCK_COTIZACIONES = pd.DataFrame({
    "Model number / SKU":    ["MG-CN-A100", "MG-CN-B200", "MG-CN-C300", "MG-CN-D400", "MG-CN-E500"],
    "FOB Price USD & Port":  ["11.80 - Shenzhen", "13.50 - Ningbo", "10.20 - Guangzhou", "14.90 - Shanghai", "12.00 - Ningbo"],
    "CTN Size L*W*H (cm)":  ["58*38*32", "62*42*36", "55*35*30", "65*44*38", "60*40*34"],
    "CTN Weight (kg)":       [8.5,  10.2,  7.8,  11.5,  9.0],
    "PCS/CTN":               [6,    4,     8,    4,     6],
    "Lead time":             [25,   18,    30,   20,    22],
    "Payment terms":         ["30% dep, 70% BL", "T/T 30 days", "50% dep, 50% BL", "T/T 30 days", "30% dep, 70% BL"],
    "Photo/Specs":           [
        "Brushless motor 2400rpm, 4 massage heads, 3 speed levels, 2600mAh battery, USB-C, carry case included",
        "Motor 2200rpm percusion, 5 heads, 6 speed levels, 3000mAh battery lithium, LCD screen, travel bag",
        "Motor 1800rpm basic model, 2 heads, 2 speeds, 1800mAh, micro-USB",
        "Brushless 2500rpm quiet motor, 4 heads interchangeable, 5 speeds, 2800mAh fast charge, OLED display",
        "2400rpm motor, 4 heads, 3 speed settings, 2400mAh battery, USB-C charging, foam case",
    ],
})

MOCK_SPECS_REF = """Potencia: Motor Brushless 2400rpm
Batería: mínimo 2500mAh, carga USB-C
Modos/Velocidades: 3 o más niveles de velocidad
Cabezales: 4 cabezales de masaje incluidos
Extras deseables: estuche de transporte, pantalla LCD"""


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS — MATCHEADOR
# ─────────────────────────────────────────────────────────────────────────────
def tokenize(text: str) -> set:
    """Convierte texto en un set de tokens en minúsculas."""
    tokens = re.findall(r'\b\w+\b', str(text).lower())
    stop = {"the","a","an","of","and","or","for","in","with","to","on","is","are","cm","mm","kg"}
    return set(t for t in tokens if t not in stop and len(t) > 1)


def score_match(query: str, candidate: str) -> float:
    """Calcula similitud entre query y candidate (0-1) con combinación de métodos."""
    q_tokens = tokenize(query)
    c_tokens = tokenize(candidate)

    # Jaccard sobre tokens
    intersection = q_tokens & c_tokens
    union = q_tokens | c_tokens
    jaccard = len(intersection) / max(len(union), 1)

    # SequenceMatcher sobre strings completos
    seq = difflib.SequenceMatcher(None, str(query).lower(), str(candidate).lower()).ratio()

    return round(0.65 * jaccard + 0.35 * seq, 4)


def notas_diferencias(query: str, candidate: str) -> str:
    """Genera texto de notas sobre tokens coincidentes y faltantes."""
    q_tokens = tokenize(query)
    c_tokens = tokenize(candidate)
    matched = q_tokens & c_tokens
    missing = q_tokens - c_tokens
    extra   = c_tokens - q_tokens

    parts = []
    if matched:
        parts.append(f"✔ Coincide: {', '.join(sorted(matched)[:6])}")
    if missing:
        parts.append(f"✘ Faltante en catálogo: {', '.join(sorted(missing)[:4])}")
    if extra:
        parts.append(f"＋ Extra en catálogo: {', '.join(sorted(extra)[:4])}")
    return " | ".join(parts) if parts else "Sin datos suficientes"


def run_matching(df_req: pd.DataFrame, df_cat: pd.DataFrame) -> pd.DataFrame:
    """Ejecuta el motor de matching y retorna DataFrame de resultados."""
    results = []
    cat_combined = (
        df_cat["Product Name"].fillna("").astype(str) + " " +
        df_cat["Specs/Highlights"].fillna("").astype(str)
    )

    for _, req_row in df_req.iterrows():
        query = str(req_row.get("SKU/Especificación Buscada", ""))
        categoria = str(req_row.get("Categoría", ""))

        scores = cat_combined.apply(lambda c: score_match(query, c))
        best_idx = scores.idxmax()
        best_score = scores[best_idx]
        best_cat_row = df_cat.iloc[best_idx]

        notas = notas_diferencias(
            query,
            best_cat_row.get("Product Name", "") + " " + best_cat_row.get("Specs/Highlights", "")
        )

        results.append({
            "Producto Requerido":          query,
            "Categoría":                   categoria,
            "Match — Nombre Catálogo":     best_cat_row.get("Product Name", ""),
            "Modelo / SKU Proveedor":      best_cat_row.get("Model Number", ""),
            "Score (%)":                   round(best_score * 100, 1),
            "Notas / Diferencias":         notas,
        })

    return pd.DataFrame(results)


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS — COTIZACIONES
# ─────────────────────────────────────────────────────────────────────────────
def parse_fob_price(val: str) -> float:
    """Extrae el precio numérico de un string tipo '12.50 - Ningbo'."""
    m = re.search(r'[\d]+\.?[\d]*', str(val))
    return float(m.group()) if m else 0.0


def parse_dimensions(val: str):
    """Extrae L, W, H de un string como '60*40*35' o '60x40x35'."""
    nums = re.findall(r'[\d]+\.?[\d]*', str(val))
    if len(nums) >= 3:
        return float(nums[0]), float(nums[1]), float(nums[2])
    return None, None, None


def calc_cbm_unit(l, w, h, pcs) -> float:
    """CBM unitario = (L*W*H / 1_000_000) / PCS."""
    if None in (l, w, h) or pcs == 0:
        return 0.0
    return round((l * w * h / 1_000_000) / pcs, 5)


def calc_tech_match(specs_text: str, ref_specs: str) -> float:
    """Score técnico: intersección de tokens entre specs del proveedor y referencia."""
    q = tokenize(ref_specs)
    c = tokenize(specs_text)
    if not q:
        return 0.5
    return round(len(q & c) / max(len(q), 1), 4)


def normalize_series(s: pd.Series, invert=False) -> pd.Series:
    """Normaliza una serie a rango 0-1. invert=True para que menor sea mejor."""
    mn, mx = s.min(), s.max()
    if mx == mn:
        return pd.Series([0.5] * len(s), index=s.index)
    norm = (s - mn) / (mx - mn)
    return 1 - norm if invert else norm


def _find_col(df: pd.DataFrame, candidates: list[str]) -> str | None:
    """Busca la primera columna del df cuyo nombre (case-insensitive, sin espacios extras)
    coincida con alguno de los candidatos dados. Retorna el nombre real de la columna o None."""
    normalized = {c.strip().lower(): c for c in df.columns}
    for cand in candidates:
        key = cand.strip().lower()
        if key in normalized:
            return normalized[key]
    # Búsqueda parcial como último recurso
    for cand in candidates:
        for real_col in df.columns:
            if cand.lower() in real_col.lower():
                return real_col
    return None


def build_scoring(df: pd.DataFrame, ref_specs: str,
                  w_precio: float, w_cbm: float, w_lead: float, w_tech: float) -> pd.DataFrame:
    """Construye todas las columnas calculadas y el Score Final ponderado.
    Detecta nombres de columna de forma flexible para tolerar variaciones del usuario."""
    df = df.copy()

    # ── Detección flexible de columnas ────────────────────────────────────
    col_fob   = _find_col(df, ["FOB Price USD & Port", "FOB Price", "fob price", "precio fob", "fob"])
    col_dims  = _find_col(df, ["CTN Size L*W*H (cm)", "CTN Size", "ctn size", "size l*w*h", "dimensions", "dims"])
    col_pcs   = _find_col(df, ["PCS/CTN", "pcs/ctn", "pcs ctn", "units per carton", "pcs"])
    col_lead  = _find_col(df, ["Lead time", "lead time", "leadtime", "tiempo entrega", "días", "days"])
    col_specs = _find_col(df, ["Photo/Specs", "Specs", "specs", "photo/specs", "especificaciones", "descripcion", "description"])
    col_sku   = _find_col(df, ["Model number / SKU", "model number", "sku", "modelo", "model"])

    # Si faltan columnas críticas, crear con defaults para no romper
    if col_fob is None:
        df["FOB Price USD & Port"] = "0 - N/A"
        col_fob = "FOB Price USD & Port"
    if col_dims is None:
        df["CTN Size L*W*H (cm)"] = "50*40*30"
        col_dims = "CTN Size L*W*H (cm)"
    if col_pcs is None:
        df["PCS/CTN"] = 1
        col_pcs = "PCS/CTN"
    if col_lead is None:
        df["Lead time"] = 30
        col_lead = "Lead time"
    if col_specs is None:
        df["Photo/Specs"] = ""
        col_specs = "Photo/Specs"
    if col_sku is None:
        df["Model number / SKU"] = [f"PROV-{i+1}" for i in range(len(df))]
        col_sku = "Model number / SKU"

    # Alias internos estandarizados para el resto de la función
    df["_col_fob"]   = df[col_fob]
    df["_col_dims"]  = df[col_dims]
    df["_col_pcs"]   = df[col_pcs]
    df["_col_lead"]  = df[col_lead]
    df["_col_specs"] = df[col_specs]
    df["_col_sku"]   = df[col_sku]

    # Columna estandarizada para display
    df["Model number / SKU"] = df["_col_sku"]

    # Precio FOB
    df["_fob"] = df["_col_fob"].apply(parse_fob_price)

    # Dimensiones y CBM
    dims = df["_col_dims"].apply(lambda v: pd.Series(parse_dimensions(v), index=["_L","_W","_H"]))
    df = pd.concat([df, dims], axis=1)
    df["_col_pcs"] = pd.to_numeric(df["_col_pcs"], errors="coerce").fillna(1)
    df["CBM Unitario"] = df.apply(lambda r: calc_cbm_unit(r["_L"], r["_W"], r["_H"], r["_col_pcs"]), axis=1)

    # Lead time numérico
    df["_lead"] = pd.to_numeric(df["_col_lead"], errors="coerce").fillna(30)

    # Technical match
    df["Tech Match (%)"] = df["_col_specs"].apply(
        lambda s: round(calc_tech_match(str(s), ref_specs) * 100, 1)
    )

    # Normalización (precio y lead: menor es mejor → invert)
    df["_n_precio"] = normalize_series(df["_fob"], invert=True)
    df["_n_cbm"]   = normalize_series(df["CBM Unitario"], invert=True)
    df["_n_lead"]  = normalize_series(df["_lead"], invert=True)
    df["_n_tech"]  = normalize_series(df["Tech Match (%)"])

    total_w = w_precio + w_cbm + w_lead + w_tech
    if total_w == 0:
        total_w = 1

    df["Score Final (%)"] = (
        (df["_n_precio"] * w_precio +
         df["_n_cbm"]   * w_cbm   +
         df["_n_lead"]  * w_lead  +
         df["_n_tech"]  * w_tech) / total_w * 100
    ).round(1)

    # Puerto
    df["Puerto FOB"] = df["_col_fob"].apply(
        lambda v: re.sub(r'[\d\.\s\-]+', '', str(v)).strip()
    )

    # Columnas estandarizadas para display
    df["Precio FOB (USD)"]  = df["_fob"]
    df["Lead Time (días)"]  = df["_lead"].astype(int)
    df["PCS/CTN"]           = df["_col_pcs"]
    df["Photo/Specs"]       = df["_col_specs"]

    col_pay = _find_col(df, ["Payment terms", "payment terms", "terminos pago", "terms"])
    df["Payment terms"] = df[col_pay] if col_pay else "—"

    cols_drop = [c for c in df.columns if c.startswith("_col_") or c in ("_fob", "_lead", "_L", "_W", "_H")]
    return df.drop(columns=cols_drop, errors="ignore")


# ─────────────────────────────────────────────────────────────────────────────
# UTILIDADES DE CARGA
# ─────────────────────────────────────────────────────────────────────────────
def load_file(uploaded) -> pd.DataFrame | None:
    """Lee CSV o Excel desde un UploadedFile (carga cruda, sin smart parsing)."""
    if uploaded is None:
        return None
    name = uploaded.name.lower()
    try:
        if name.endswith(".csv"):
            return pd.read_csv(uploaded)
        return pd.read_excel(uploaded)
    except Exception as e:
        st.error(f"Error leyendo archivo: {e}")
        return None


# ─────────────────────────────────────────────────────────────────────────────
# SMART INGESTION ENGINE — análisis semántico vía Claude API
# ─────────────────────────────────────────────────────────────────────────────

def _extract_raw_rows(uploaded) -> tuple[list[list], str]:
    """
    Lee el archivo como lista de listas (raw), sin asumir headers.
    Retorna (rows, file_type).
    """
    import openpyxl
    name = uploaded.name.lower()
    uploaded.seek(0)

    if name.endswith(".csv"):
        import csv, io as _io
        content = uploaded.read().decode("utf-8", errors="replace")
        reader = csv.reader(_io.StringIO(content))
        rows = [row for row in reader]
        return rows, "csv"
    else:
        wb = openpyxl.load_workbook(uploaded, read_only=True, data_only=True)
        ws = wb.active
        rows = []
        for row in ws.iter_rows(values_only=True):
            rows.append([str(v) if v is not None else "" for v in row])
        return rows, "xlsx"


def _serialize_for_claude(rows: list[list], max_rows: int = 40) -> str:
    """Serializa las primeras N filas del archivo como texto para mandarlo a Claude."""
    lines = []
    for i, row in enumerate(rows[:max_rows]):
        non_empty = [str(c).strip() for c in row if str(c).strip() not in ("", "None")]
        if non_empty:
            lines.append(f"Fila {i+1}: {' | '.join(non_empty)}")
    return "\n".join(lines)


def _call_claude_for_schema(raw_text: str) -> dict:
    """
    Llama a la API de Claude para que analice el archivo y retorne:
    - header_row: número de fila (1-indexed) donde están los encabezados reales
    - data_start_row: primera fila con datos reales
    - column_mapping: dict {nombre_real_en_archivo -> nombre_estandar}
    - supplier_metadata: dict con info de empresa detectada
    - confidence: float 0-1
    """
    import json, requests

    SYSTEM = """Sos un experto en parseo de planillas de cotizaciones de comercio internacional.
Tu tarea es analizar el contenido RAW de un archivo (CSV o Excel) y responder ÚNICAMENTE con un JSON válido, sin texto adicional, sin markdown, sin explicaciones.

El JSON debe tener exactamente esta estructura:
{
  "header_row": <número de fila 1-indexed donde están los headers reales de la tabla>,
  "data_start_row": <número de fila 1-indexed donde comienzan los datos reales>,
  "column_mapping": {
    "<nombre exacto de columna en el archivo>": "<nombre estándar>"
  },
  "supplier_metadata": {
    "company_name": "<nombre de empresa o null>",
    "contact": "<nombre de contacto o null>",
    "email": "<email o null>",
    "phone": "<teléfono o null>",
    "payment_terms": "<términos de pago o null>",
    "port": "<puerto FOB o null>",
    "lead_time": "<lead time global o null>"
  },
  "confidence": <número entre 0 y 1>
}

Los nombres estándar que debés usar en column_mapping son EXACTAMENTE estos:
- "FOB Price USD & Port" → para columnas de precio FOB
- "CTN Size L*W*H (cm)" → para columnas de dimensiones de caja
- "CTN Weight (kg)" → para columnas de peso de caja
- "PCS/CTN" → para columnas de unidades por caja
- "Lead time" → para columnas de tiempo de entrega
- "Payment terms" → para columnas de términos de pago
- "Model number / SKU" → para columnas de modelo o SKU
- "Photo/Specs" → para columnas de descripción, specs o características del producto
- "Quantity" → para columnas de cantidad solicitada
- "Reference Link" → para columnas de link de referencia
- "IGNORE" → para columnas que no corresponden a ningún campo útil (fotos, imágenes, columnas vacías)

Si una columna de precio NO incluye el puerto, igual mapeala a "FOB Price USD & Port".
Si hay metadata de empresa en filas superiores (fuera de la tabla), extraela en supplier_metadata.
"""

    USER = f"""Analizá este archivo y respondé con el JSON:\n\n{raw_text}"""

    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 1000,
                "system": SYSTEM,
                "messages": [{"role": "user", "content": USER}],
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        raw_json = data["content"][0]["text"].strip()
        # Limpiar posibles backticks
        raw_json = re.sub(r"^```(?:json)?", "", raw_json).rstrip("`").strip()
        return json.loads(raw_json)
    except Exception as e:
        return {
            "header_row": None,
            "data_start_row": None,
            "column_mapping": {},
            "supplier_metadata": {},
            "confidence": 0.0,
            "_error": str(e),
        }


def smart_ingest(uploaded) -> tuple[pd.DataFrame | None, dict, dict]:
    """
    Pipeline completo de ingesta inteligente.
    Retorna: (df_normalizado, supplier_metadata, schema_info)
    - df_normalizado tiene columnas con los nombres estándar
    - supplier_metadata tiene info de empresa extraída del header
    - schema_info tiene el mapeo completo detectado por Claude
    """
    # 1. Leer raw
    rows, ftype = _extract_raw_rows(uploaded)

    # 2. Serializar para Claude
    raw_text = _serialize_for_claude(rows, max_rows=50)

    # 3. Claude analiza el schema
    schema = _call_claude_for_schema(raw_text)

    if schema.get("confidence", 0) < 0.1 or not schema.get("header_row"):
        # Fallback: intentar detección heurística
        schema = _heuristic_schema_detect(rows)

    # 4. Construir DataFrame desde la fila de headers detectada
    header_row_idx = (schema.get("header_row") or 1) - 1  # 0-indexed
    data_start_idx = (schema.get("data_start_row") or header_row_idx + 2) - 1

    headers = [str(c).strip() if str(c).strip() not in ("", "None") else f"Col_{i}"
               for i, c in enumerate(rows[header_row_idx])]

    data_rows = []
    for row in rows[data_start_idx:]:
        # Saltar filas completamente vacías
        non_empty = [str(c).strip() for c in row if str(c).strip() not in ("", "None")]
        if non_empty:
            # Padear/truncar a la longitud de headers
            padded = list(row) + [""] * max(0, len(headers) - len(row))
            data_rows.append(padded[:len(headers)])

    if not data_rows:
        return None, schema.get("supplier_metadata", {}), schema

    df = pd.DataFrame(data_rows, columns=headers)

    # 5. Renombrar columnas según el mapeo de Claude
    col_map = schema.get("column_mapping", {})
    rename_dict = {}
    for orig_col, std_col in col_map.items():
        if std_col == "IGNORE":
            continue
        # Buscar la columna en el df (coincidencia flexible)
        for df_col in df.columns:
            if df_col.strip().lower() == orig_col.strip().lower():
                rename_dict[df_col] = std_col
                break

    df = df.rename(columns=rename_dict)

    # Deduplicar: si dos columnas quedaron con el mismo nombre estándar,
    # priorizar la que tiene más datos no vacíos
    seen_std = {}
    final_rename = {}
    for orig_col in list(df.columns):
        std = col_map.get(orig_col, orig_col)
        if std == "IGNORE" or std == orig_col:
            continue
        if std in seen_std:
            # Comparar contenido: quedarse con la que tiene más valores
            existing = seen_std[std]
            count_existing = df[existing].replace("", pd.NA).notna().sum()
            count_new = df[orig_col].replace("", pd.NA).notna().sum() if orig_col in df.columns else 0
            if count_new > count_existing:
                final_rename[existing] = f"_dup_{existing}"
                seen_std[std] = orig_col
            else:
                final_rename[orig_col] = f"_dup_{orig_col}"
        else:
            seen_std[std] = orig_col

    df = df.rename(columns=final_rename)

    # Eliminar columnas IGNORE, vacías y duplicados descartados
    ignore_cols = {orig for orig, std in col_map.items() if std == "IGNORE"}
    cols_to_drop = []
    for _c in list(df.columns):
        if _c in ignore_cols or _c.startswith("_dup_"):
            cols_to_drop.append(_c)
            continue
        try:
            if bool(df[_c].replace("", pd.NA).isna().all()):
                cols_to_drop.append(_c)
        except Exception:
            pass
    df = df.drop(columns=cols_to_drop, errors="ignore")

    # 7. Si supplier tiene payment_terms y la columna no existe en df, agregarla
    meta = schema.get("supplier_metadata", {})
    if "Payment terms" not in df.columns and meta.get("payment_terms"):
        df["Payment terms"] = meta["payment_terms"]
    if "Lead time" not in df.columns and meta.get("lead_time"):
        df["Lead time"] = meta["lead_time"]

    return df, meta, schema


def _heuristic_schema_detect(rows: list[list]) -> dict:
    """
    Detección heurística de schema como fallback si Claude no está disponible.
    Busca la fila con más celdas no vacías que parezca un header.
    """
    KNOWN_HEADERS = {
        "fob": "FOB Price USD & Port", "price": "FOB Price USD & Port",
        "precio": "FOB Price USD & Port",
        "ctn size": "CTN Size L*W*H (cm)", "size": "CTN Size L*W*H (cm)",
        "dimension": "CTN Size L*W*H (cm)",
        "ctn weight": "CTN Weight (kg)", "weight": "CTN Weight (kg)", "peso": "CTN Weight (kg)",
        "pcs": "PCS/CTN", "pieces": "PCS/CTN", "qty per": "PCS/CTN",
        "lead": "Lead time", "tiempo": "Lead time",
        "payment": "Payment terms", "terms": "Payment terms",
        "sku": "Model number / SKU", "model": "Model number / SKU",
        "spec": "Photo/Specs", "description": "Photo/Specs", "highlight": "Photo/Specs",
    }

    best_row = 0
    best_score = 0
    for i, row in enumerate(rows[:20]):
        non_empty = [str(c).strip() for c in row if str(c).strip() not in ("", "None")]
        score = sum(1 for c in non_empty if any(k in c.lower() for k in KNOWN_HEADERS))
        if score > best_score:
            best_score = score
            best_row = i

    col_map = {}
    for cell in rows[best_row]:
        cell_str = str(cell).strip()
        if not cell_str or cell_str == "None":
            continue
        matched = "IGNORE"
        for k, v in KNOWN_HEADERS.items():
            if k in cell_str.lower():
                matched = v
                break
        col_map[cell_str] = matched

    return {
        "header_row": best_row + 1,
        "data_start_row": best_row + 2,
        "column_mapping": col_map,
        "supplier_metadata": {},
        "confidence": 0.5,
    }


def df_to_excel_bytes(df: pd.DataFrame) -> bytes:
    """Convierte DataFrame a bytes de Excel para descarga."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Resultados")
    return buf.getvalue()


def score_color(score: float) -> str:
    if score >= 65:
        return "badge-high"
    elif score >= 35:
        return "badge-mid"
    return "badge-low"


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="brand-header">
        <div class="brand-icon">🔗</div>
        <div>
            <div class="brand-name">SUPPLY CHAIN<br>INTELLIGENCE</div>
            <div class="brand-sub">v1.0 · Suite Corporativa</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    modulo = st.selectbox(
        "MÓDULO ACTIVO",
        options=["📦 Matcheador de Catálogos", "📊 Comparador de Cotizaciones"],
        help="Selecciona el módulo que deseas utilizar"
    )

    st.markdown("---")
    st.markdown("""
    <div style="color:#8b949e; font-size:0.7rem; line-height:1.6; padding:0.5rem 0;">
    <b style="color:#58a6ff;">Módulo 1</b> — Cruce automático de<br>
    requerimientos vs catálogo proveedor.<br><br>
    <b style="color:#58a6ff;">Módulo 2</b> — Comparación inteligente<br>
    de cotizaciones con scoring dinámico<br>
    y cálculo automático de CBM.
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# MÓDULO 1: MATCHEADOR DE CATÁLOGOS
# ─────────────────────────────────────────────────────────────────────────────
if modulo == "📦 Matcheador de Catálogos":

    st.markdown("## 📦 Matcheador Automático de Catálogos")
    st.markdown(
        "<p style='color:#8b949e; margin-top:-0.5rem;'>Cruzá tus requerimientos contra el catálogo del proveedor en segundos.</p>",
        unsafe_allow_html=True
    )

    tab_config, tab_resultados = st.tabs(["⚙️  Configuración y Carga", "📋  Resultados del Cruce"])

    with tab_config:
        col_l, col_r = st.columns(2, gap="large")

        with col_l:
            st.markdown("""
            <div class="section-header">
                <h3>📁 Mis Requerimientos</h3>
                <p>CSV/Excel con columnas: "SKU/Especificación Buscada" y "Categoría"</p>
            </div>
            """, unsafe_allow_html=True)
            file_req = st.file_uploader(
                "Subir archivo de requerimientos",
                type=["csv","xlsx","xls"],
                key="req_file",
                label_visibility="collapsed"
            )
            if file_req:
                fkey = f"req_{file_req.name}_{file_req.size}"
                if fkey not in st.session_state:
                    with st.spinner("🧠 Detectando estructura del archivo..."):
                        df_req_parsed, _, req_schema = smart_ingest(file_req)
                    st.session_state[fkey] = (df_req_parsed, req_schema)
                else:
                    df_req_parsed, req_schema = st.session_state[fkey]

                if df_req_parsed is not None:
                    # Asegurar que tenga al menos la columna de búsqueda
                    if "SKU/Especificación Buscada" not in df_req_parsed.columns:
                        # Tomar la primera columna no vacía como especificación
                        first_col = df_req_parsed.columns[0]
                        df_req_parsed = df_req_parsed.rename(columns={first_col: "SKU/Especificación Buscada"})
                    if "Categoría" not in df_req_parsed.columns:
                        df_req_parsed["Categoría"] = "Sin categoría"
                    df_req_input = df_req_parsed
                    st.success(f"✔ {len(df_req_input)} productos requeridos detectados (fila headers: {req_schema.get('header_row','?')})")
                    st.dataframe(df_req_input.head(5), use_container_width=True, height=200)
                else:
                    st.error("❌ No se pudo leer el archivo de requerimientos.")
                    df_req_input = MOCK_REQUERIMIENTOS
            else:
                st.info("ℹ Sin archivo — se usarán datos de ejemplo (7 productos)")
                st.dataframe(MOCK_REQUERIMIENTOS, use_container_width=True, height=220)
                df_req_input = MOCK_REQUERIMIENTOS

        with col_r:
            st.markdown("""
            <div class="section-header">
                <h3>📂 Catálogo del Proveedor</h3>
                <p>CSV/Excel con columnas: "Model Number", "Product Name", "Specs/Highlights"</p>
            </div>
            """, unsafe_allow_html=True)
            input_method = st.radio(
                "Método de carga del catálogo",
                ["📎 Subir archivo", "📝 Pegar texto"],
                horizontal=True, label_visibility="collapsed"
            )

            df_cat_input = None

            if input_method == "📎 Subir archivo":
                file_cat = st.file_uploader(
                    "Subir catálogo",
                    type=["csv","xlsx","xls"],
                    key="cat_file",
                    label_visibility="collapsed"
                )
                if file_cat:
                    fkey = f"cat_{file_cat.name}_{file_cat.size}"
                    if fkey not in st.session_state:
                        with st.spinner("🧠 Detectando estructura del catálogo..."):
                            df_cat_parsed, _, cat_schema = smart_ingest(file_cat)
                        st.session_state[fkey] = (df_cat_parsed, cat_schema)
                    else:
                        df_cat_parsed, cat_schema = st.session_state[fkey]

                    if df_cat_parsed is not None:
                        # Asegurar columnas mínimas del catálogo
                        col_renames = {}
                        if "Model number / SKU" in df_cat_parsed.columns and "Model Number" not in df_cat_parsed.columns:
                            col_renames["Model number / SKU"] = "Model Number"
                        if "Photo/Specs" in df_cat_parsed.columns and "Specs/Highlights" not in df_cat_parsed.columns:
                            col_renames["Photo/Specs"] = "Specs/Highlights"
                        df_cat_parsed = df_cat_parsed.rename(columns=col_renames)
                        # Si no hay Product Name, usar primera columna de texto
                        if "Product Name" not in df_cat_parsed.columns:
                            text_cols = [c for c in df_cat_parsed.columns if c not in ("Model Number", "Specs/Highlights")]
                            if text_cols:
                                df_cat_parsed = df_cat_parsed.rename(columns={text_cols[0]: "Product Name"})
                            else:
                                df_cat_parsed["Product Name"] = df_cat_parsed.iloc[:, 0]
                        df_cat_input = df_cat_parsed
                        st.success(f"✔ {len(df_cat_input)} productos detectados en catálogo")
                        st.dataframe(df_cat_input.head(5), use_container_width=True, height=200)
                    else:
                        st.error("❌ No se pudo leer el catálogo.")
                        df_cat_input = MOCK_CATALOGO
                else:
                    st.info("ℹ Sin archivo — se usarán datos de ejemplo (14 productos)")
                    st.dataframe(MOCK_CATALOGO.head(5), use_container_width=True, height=200)
                    df_cat_input = MOCK_CATALOGO

            else:
                raw_text = st.text_area(
                    "Pegar contenido del catálogo (formato: Modelo | Nombre | Specs, una fila por línea)",
                    height=200,
                    placeholder="MG-PRO-X1 | Pro Massage Gun | Brushless 2400rpm, 4 heads, USB-C...\nFR-90 | Foam Roller 90cm | EVA high density..."
                )
                if raw_text.strip():
                    rows = []
                    for line in raw_text.strip().split("\n"):
                        parts = [p.strip() for p in line.split("|")]
                        if len(parts) >= 3:
                            rows.append({"Model Number": parts[0], "Product Name": parts[1], "Specs/Highlights": parts[2]})
                        elif len(parts) == 2:
                            rows.append({"Model Number": parts[0], "Product Name": parts[1], "Specs/Highlights": ""})
                        elif len(parts) == 1 and parts[0]:
                            rows.append({"Model Number": "", "Product Name": parts[0], "Specs/Highlights": ""})
                    if rows:
                        df_cat_input = pd.DataFrame(rows)
                        st.success(f"✔ Parseado: {len(df_cat_input)} productos del texto")
                else:
                    st.info("ℹ Sin texto — se usarán datos de ejemplo")
                    df_cat_input = MOCK_CATALOGO

        st.markdown("---")
        col_btn, _ = st.columns([1, 3])
        with col_btn:
            run_match = st.button("🔍  EJECUTAR CRUCE", use_container_width=True)

    with tab_resultados:
        if "match_results" not in st.session_state:
            st.session_state["match_results"] = None

        if run_match or st.session_state["match_results"] is None:
            with st.spinner("Calculando similitudes..."):
                df_req_use  = df_req_input if df_req_input is not None else MOCK_REQUERIMIENTOS
                df_cat_use  = df_cat_input if df_cat_input is not None else MOCK_CATALOGO

                # Validar columnas mínimas
                req_cols = [c.lower() for c in df_req_use.columns]
                if not any("sku" in c or "especif" in c for c in req_cols):
                    st.warning("⚠ No se detectó columna 'SKU/Especificación Buscada'. Usando primera columna.")
                    df_req_use = df_req_use.rename(columns={df_req_use.columns[0]: "SKU/Especificación Buscada"})
                    if len(df_req_use.columns) > 1:
                        df_req_use["Categoría"] = df_req_use.iloc[:, 1]
                    else:
                        df_req_use["Categoría"] = "Sin categoría"

                resultado = run_matching(df_req_use, df_cat_use)
                st.session_state["match_results"] = resultado

        df_match = st.session_state["match_results"]

        if df_match is not None and not df_match.empty:
            # KPIs
            avg_score = df_match["Score (%)"].mean()
            top_match = df_match.loc[df_match["Score (%)"].idxmax()]
            low_match = df_match.loc[df_match["Score (%)"].idxmin()]

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Productos Cruzados", len(df_match))
            c2.metric("Score Promedio", f"{avg_score:.1f}%")
            c3.metric("Mejor Match", f"{top_match['Score (%)']:.1f}%", top_match["Producto Requerido"][:25])
            c4.metric("Match más Bajo", f"{low_match['Score (%)']:.1f}%", low_match["Producto Requerido"][:25])

            st.markdown("---")
            st.markdown("""
            <div class="section-header">
                <h3>Tabla de Resultados del Cruce</h3>
                <p>Ordenado de mayor a menor coincidencia</p>
            </div>
            """, unsafe_allow_html=True)

            df_display = df_match.sort_values("Score (%)", ascending=False).reset_index(drop=True)

            # Filtro por score mínimo
            min_score = st.slider(
                "Filtrar: Score mínimo (%)",
                0, 100, 0, 5,
                help="Oculta matches con score por debajo del umbral"
            )
            df_display = df_display[df_display["Score (%)"] >= min_score]

            st.dataframe(
                df_display,
                use_container_width=True,
                height=420,
                column_config={
                    "Score (%)": st.column_config.ProgressColumn(
                        "Score (%)", min_value=0, max_value=100, format="%.1f%%"
                    ),
                    "Notas / Diferencias": st.column_config.TextColumn(width="large"),
                }
            )

            st.markdown("---")
            col_dl1, col_dl2, _ = st.columns([1, 1, 2])
            with col_dl1:
                st.download_button(
                    "⬇  Descargar Excel",
                    data=df_to_excel_bytes(df_display),
                    file_name="reporte_cruce_catalogos.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            with col_dl2:
                st.download_button(
                    "⬇  Descargar CSV",
                    data=df_display.to_csv(index=False).encode("utf-8"),
                    file_name="reporte_cruce_catalogos.csv",
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("Presioná 'EJECUTAR CRUCE' en la pestaña de Configuración para ver los resultados.")


# ─────────────────────────────────────────────────────────────────────────────
# MÓDULO 2: COMPARADOR DE COTIZACIONES
# ─────────────────────────────────────────────────────────────────────────────
elif modulo == "📊 Comparador de Cotizaciones":

    st.markdown("## 📊 Comparador Inteligente de Cotizaciones")
    st.markdown(
        "<p style='color:#8b949e; margin-top:-0.5rem;'>Dashboard logístico con scoring ponderado, CBM automático y análisis técnico.</p>",
        unsafe_allow_html=True
    )

    tab_entrada, tab_scoring, tab_resultados = st.tabs([
        "⚙️  Datos de Entrada", "⚖️  Ponderación", "🏆  Resultados"
    ])

    # ── Tab 1: Entrada ────────────────────────────────────────────────────────
    with tab_entrada:
        col_ref, col_specs = st.columns([1, 1], gap="large")

        with col_ref:
            st.markdown("""
            <div class="section-header">
                <h3>🔗 Link de Referencia</h3>
                <p>URL del producto ideal (Amazon, Therabody, etc.)</p>
            </div>
            """, unsafe_allow_html=True)
            link_ref = st.text_input(
                "URL de referencia",
                value="https://www.therabody.com/us/en-us/theragun-prime.html",
                label_visibility="collapsed"
            )
            st.caption(f"Referencia actual: {link_ref[:60]}..." if len(link_ref) > 60 else link_ref)

        with col_specs:
            st.markdown("""
            <div class="section-header">
                <h3>📋 Especificaciones Técnicas Clave</h3>
                <p>Detallá las specs que debe tener el producto ideal</p>
            </div>
            """, unsafe_allow_html=True)
            specs_ref = st.text_area(
                "Especificaciones técnicas del producto de referencia",
                value=MOCK_SPECS_REF,
                height=160,
                label_visibility="collapsed"
            )

        st.markdown("---")
        st.markdown("""
        <div class="section-header">
            <h3>📤 Planilla de Cotizaciones de Proveedores</h3>
            <p>CSV/Excel con las 8 columnas logísticas requeridas, o URL pública de Google Sheets</p>
        </div>
        """, unsafe_allow_html=True)

        load_col1, load_col2 = st.columns([2, 1], gap="large")
        with load_col1:
            file_cot = st.file_uploader(
                "Subir planilla de cotizaciones",
                type=["csv","xlsx","xls"],
                key="cot_file",
                label_visibility="collapsed"
            )
        with load_col2:
            url_sheets = st.text_input(
                "O URL pública de Google Sheets (CSV export)",
                placeholder="https://docs.google.com/spreadsheets/d/.../export?format=csv",
                label_visibility="collapsed"
            )

        df_cot_input = None
        supplier_meta = {}

        if file_cot:
            # Detectar si ya fue procesado este archivo (evitar re-llamar API en cada render)
            file_key = f"smart_{file_cot.name}_{file_cot.size}"

            if file_key not in st.session_state:
                with st.spinner("🧠 Analizando estructura del archivo con IA..."):
                    df_parsed, meta, schema = smart_ingest(file_cot)
                st.session_state[file_key] = (df_parsed, meta, schema)
            else:
                df_parsed, meta, schema = st.session_state[file_key]

            supplier_meta = meta

            # ── Panel de resultados del análisis ──────────────────────────
            if schema.get("confidence", 0) > 0:
                conf = schema.get("confidence", 0)
                conf_color = "#3fb950" if conf > 0.7 else "#d29922" if conf > 0.4 else "#f85149"
                conf_label = "Alta" if conf > 0.7 else "Media" if conf > 0.4 else "Baja"

                st.markdown(f"""
                <div style="background:#161b22; border:1px solid #30363d; border-radius:8px;
                            padding:1rem 1.5rem; margin:0.75rem 0;">
                  <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
                    <span style="color:#f0f6fc; font-weight:600; font-size:0.9rem;">
                      🧠 Análisis Inteligente del Archivo
                    </span>
                    <span style="color:{conf_color}; font-family:'IBM Plex Mono',monospace;
                                 font-size:0.8rem; border:1px solid {conf_color};
                                 padding:0.1rem 0.5rem; border-radius:4px;">
                      Confianza {conf_label}: {conf*100:.0f}%
                    </span>
                  </div>
                  <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.5rem; font-size:0.8rem;">
                    <div><span style="color:#8b949e;">Headers detectados en:</span>
                         <span style="color:#58a6ff; font-family:monospace;"> Fila {schema.get('header_row','?')}</span></div>
                    <div><span style="color:#8b949e;">Datos desde:</span>
                         <span style="color:#58a6ff; font-family:monospace;"> Fila {schema.get('data_start_row','?')}</span></div>
                    <div><span style="color:#8b949e;">Columnas mapeadas:</span>
                         <span style="color:#58a6ff; font-family:monospace;"> {len([v for v in schema.get('column_mapping',{}).values() if v!='IGNORE'])}</span></div>
                    <div><span style="color:#8b949e;">Filas de datos:</span>
                         <span style="color:#58a6ff; font-family:monospace;"> {len(df_parsed) if df_parsed is not None else 0}</span></div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                # Mapeo de columnas detectado
                col_map = schema.get("column_mapping", {})
                if col_map:
                    with st.expander("🗂 Ver mapeo de columnas detectado por IA", expanded=False):
                        map_data = [
                            {"Columna en archivo": orig, "→ Campo estándar": std,
                             "Estado": "✔ Mapeada" if std != "IGNORE" else "— Ignorada"}
                            for orig, std in col_map.items() if orig.strip()
                        ]
                        st.dataframe(pd.DataFrame(map_data), use_container_width=True, hide_index=True)

                # Metadata del proveedor
                if any(v for v in meta.values() if v):
                    with st.expander("🏢 Metadata del proveedor detectada", expanded=True):
                        meta_cols = st.columns(3)
                        meta_fields = [
                            ("Empresa", meta.get("company_name")),
                            ("Contacto", meta.get("contact")),
                            ("Email", meta.get("email")),
                            ("Teléfono", meta.get("phone")),
                            ("Puerto FOB", meta.get("port")),
                            ("Lead Time Global", meta.get("lead_time")),
                            ("Términos de Pago", meta.get("payment_terms")),
                        ]
                        for i, (label, value) in enumerate(meta_fields):
                            if value:
                                meta_cols[i % 3].markdown(
                                    f"<div style='font-size:0.75rem;color:#8b949e;'>{label}</div>"
                                    f"<div style='font-size:0.85rem;color:#f0f6fc;margin-bottom:0.5rem;'>{value}</div>",
                                    unsafe_allow_html=True
                                )

            if df_parsed is not None and not df_parsed.empty:
                df_cot_input = df_parsed
                st.success(f"✔ {len(df_cot_input)} fila(s) de datos procesada(s) correctamente")

                # Correcciones manuales
                with st.expander("✏️ Correcciones manuales (opcional)", expanded=False):
                    st.markdown("""
                    <div style='color:#8b949e; font-size:0.78rem; margin-bottom:0.5rem;'>
                    Si alguna columna no fue mapeada correctamente, podés editarla directamente acá.
                    Los cambios se aplican antes del scoring.
                    </div>
                    """, unsafe_allow_html=True)

                    std_cols = [
                        "FOB Price USD & Port", "CTN Size L*W*H (cm)", "CTN Weight (kg)",
                        "PCS/CTN", "Lead time", "Payment terms", "Model number / SKU", "Photo/Specs"
                    ]
                    missing_std = [c for c in std_cols if c not in df_cot_input.columns]
                    if missing_std:
                        st.warning(f"⚠ Columnas estándar no detectadas: **{', '.join(missing_std)}**")
                        st.markdown("*Podés mapearlas manualmente:*")
                        for std_col in missing_std:
                            available = ["(ninguna)"] + [c for c in df_cot_input.columns]
                            sel = st.selectbox(
                                f"Columna que representa **{std_col}**",
                                options=available,
                                key=f"manual_map_{std_col}"
                            )
                            if sel != "(ninguna)":
                                df_cot_input = df_cot_input.rename(columns={sel: std_col})
                    else:
                        st.success("✔ Todas las columnas estándar detectadas correctamente.")
            else:
                st.error("❌ No se pudieron extraer datos del archivo. Verificá que tenga al menos una fila de datos.")
                df_cot_input = MOCK_COTIZACIONES

        elif url_sheets.strip():
            try:
                df_cot_input = pd.read_csv(url_sheets)
                st.success(f"✔ Google Sheets cargado: {len(df_cot_input)} filas")
            except Exception as e:
                st.error(f"Error leyendo Google Sheets: {e}")

        if df_cot_input is None:
            st.info("ℹ Sin archivo cargado — se muestran datos de ejemplo (5 cotizaciones de Massage Guns)")
            df_cot_input = MOCK_COTIZACIONES

        st.markdown("**Vista previa de datos normalizados:**")
        st.dataframe(df_cot_input, use_container_width=True, height=200)

        # Guardar en session state
        st.session_state["df_cot"] = df_cot_input
        st.session_state["specs_ref"] = specs_ref
        st.session_state["supplier_meta"] = supplier_meta

    # ── Tab 2: Ponderación ─────────────────────────────────────────────────
    with tab_scoring:
        st.markdown("""
        <div class="section-header">
            <h3>⚖️ Matriz de Ponderación Dinámica</h3>
            <p>Asigná el peso de cada variable. La suma total define el scoring relativo.</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="background:#161b22; border:1px solid #30363d; border-radius:8px; padding:1rem 1.5rem; margin-bottom:1.5rem;">
        <p style="color:#8b949e; font-size:0.82rem; margin:0;">
        💡 <b style="color:#f0f6fc;">Cómo funciona:</b> Cada proveedor recibe una puntuación normalizada en cada dimensión. 
        El Score Final pondera esas puntuaciones según los pesos asignados. No es necesario que sumen exactamente 100 — 
        el sistema normaliza automáticamente.
        </p>
        </div>
        """, unsafe_allow_html=True)

        col_s1, col_s2 = st.columns(2, gap="large")
        with col_s1:
            w_precio = st.slider(
                "💰 Peso — Precio FOB",
                0, 100, 35,
                help="Prioridad al precio más bajo (FOB USD)"
            )
            w_cbm = st.slider(
                "📦 Peso — Volumen Logístico (CBM Unitario)",
                0, 100, 20,
                help="Prioridad a menor volumen por unidad (optimiza contenedor)"
            )
        with col_s2:
            w_lead = st.slider(
                "⚡ Peso — Lead Time (Rapidez de entrega)",
                0, 100, 20,
                help="Prioridad al tiempo de producción más corto"
            )
            w_tech = st.slider(
                "🔬 Peso — Match Técnico (Specs)",
                0, 100, 25,
                help="Prioridad al cumplimiento de especificaciones técnicas"
            )

        total_w = w_precio + w_cbm + w_lead + w_tech
        pct_precio = round(w_precio / max(total_w, 1) * 100, 1)
        pct_cbm    = round(w_cbm    / max(total_w, 1) * 100, 1)
        pct_lead   = round(w_lead   / max(total_w, 1) * 100, 1)
        pct_tech   = round(w_tech   / max(total_w, 1) * 100, 1)

        st.markdown("---")
        st.markdown("**Distribución efectiva de pesos:**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("💰 Precio",   f"{pct_precio}%")
        c2.metric("📦 CBM",      f"{pct_cbm}%")
        c3.metric("⚡ Lead Time", f"{pct_lead}%")
        c4.metric("🔬 Técnico",  f"{pct_tech}%")

        st.session_state["pesos"] = (w_precio, w_cbm, w_lead, w_tech)

        st.markdown("---")
        if st.button("🚀  CALCULAR SCORING Y VER RESULTADOS", use_container_width=False):
            st.session_state["run_scoring"] = True

    # ── Tab 3: Resultados ─────────────────────────────────────────────────
    with tab_resultados:
        df_cot = st.session_state.get("df_cot", MOCK_COTIZACIONES)
        specs  = st.session_state.get("specs_ref", MOCK_SPECS_REF)
        pesos  = st.session_state.get("pesos", (35, 20, 20, 25))

        # Validación: verificar que df_cot tiene al menos alguna columna usable
        if df_cot is None or df_cot.empty:
            st.info("⚠ No hay datos de cotizaciones cargados. Cargá un archivo en la pestaña 'Datos de Entrada' o usá los datos de ejemplo.")
            st.stop()

        try:
            with st.spinner("Procesando cotizaciones y calculando scores..."):
                df_scored = build_scoring(df_cot, specs, *pesos)
        except Exception as e:
            st.error(f"❌ Error al procesar la planilla: {e}")
            st.markdown("""
            **Revisá que tu archivo tenga columnas con nombres similares a:**
            - `FOB Price USD & Port` (o `FOB Price`, `precio fob`)
            - `CTN Size L*W*H (cm)` (o `CTN Size`, `dimensions`)
            - `PCS/CTN` (o `pcs ctn`, `units per carton`)
            - `Lead time` (o `leadtime`, `días`)
            - `Photo/Specs` (o `Specs`, `descripcion`)
            - `Model number / SKU` (o `SKU`, `modelo`)
            """)
            st.stop()

        df_sorted = df_scored.sort_values("Score Final (%)", ascending=False).reset_index(drop=True)
        winner = df_sorted.iloc[0]

        # ── Winner Card ────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="winner-card">
            <h2>🏆 PROVEEDOR GANADOR</h2>
            <h1>{winner.get('Model number / SKU', 'N/A')}</h1>
            <p>Score Final: <b style="color:#3fb950; font-size:1.2rem;">{winner['Score Final (%)']:.1f}%</b> 
               &nbsp;|&nbsp; FOB: <b>USD {winner.get('Precio FOB (USD)', 0):.2f}</b> ({winner.get('Puerto FOB','')})
               &nbsp;|&nbsp; CBM unitario: <b>{winner.get('CBM Unitario', 0):.5f} m³</b>
               &nbsp;|&nbsp; Lead time: <b>{winner.get('Lead Time (días)', '—')} días</b>
               &nbsp;|&nbsp; Tech Match: <b>{winner.get('Tech Match (%)', 0):.1f}%</b>
            </p>
        </div>
        """, unsafe_allow_html=True)

        # ── KPIs comparativos ─────────────────────────────────────────────
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Proveedores Evaluados", len(df_sorted))
        c2.metric("Precio Más Bajo", f"USD {df_sorted['Precio FOB (USD)'].min():.2f}")
        c3.metric("Lead Time Mínimo", f"{int(df_sorted['Lead Time (días)'].min())} días")
        c4.metric("Mejor Tech Match", f"{df_sorted['Tech Match (%)'].max():.1f}%")

        st.markdown("---")

        # ── Tabla comparativa ──────────────────────────────────────────────
        st.markdown("""
        <div class="section-header">
            <h3>Tabla Comparativa — Ranking de Proveedores</h3>
            <p>Ordenado de mayor a menor Score Final</p>
        </div>
        """, unsafe_allow_html=True)

        display_cols = [
            "Model number / SKU",
            "Precio FOB (USD)", "Puerto FOB",
            "CBM Unitario",
            "PCS/CTN",
            "Lead Time (días)",
            "Payment terms",
            "Tech Match (%)",
            "Score Final (%)",
        ]
        display_cols = [c for c in display_cols if c in df_sorted.columns]

        st.dataframe(
            df_sorted[display_cols],
            use_container_width=True,
            height=280,
            column_config={
                "Score Final (%)": st.column_config.ProgressColumn(
                    "Score Final (%)", min_value=0, max_value=100, format="%.1f%%"
                ),
                "Tech Match (%)": st.column_config.ProgressColumn(
                    "Tech Match (%)", min_value=0, max_value=100, format="%.1f%%"
                ),
                "Precio FOB (USD)": st.column_config.NumberColumn(
                    "Precio FOB (USD)", format="$%.2f"
                ),
                "CBM Unitario": st.column_config.NumberColumn(
                    "CBM Unit. (m³)", format="%.5f"
                ),
            }
        )

        # ── Gráficos ───────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("""
        <div class="section-header">
            <h3>Análisis Visual Comparativo</h3>
        </div>
        """, unsafe_allow_html=True)

        g1, g2 = st.columns(2, gap="large")

        with g1:
            st.caption("📊 Score Final por Proveedor")
            chart_score = df_sorted.set_index("Model number / SKU")["Score Final (%)"]
            st.bar_chart(chart_score, color="#58a6ff", use_container_width=True)

        with g2:
            st.caption("💰 Precio FOB vs Tech Match")
            chart_2 = df_sorted.set_index("Model number / SKU")[["Precio FOB (USD)","Tech Match (%)"]].copy()
            st.bar_chart(chart_2, use_container_width=True)

        g3, g4 = st.columns(2, gap="large")
        with g3:
            st.caption("📦 CBM Unitario por Proveedor (menor = mejor)")
            chart_cbm = df_sorted.set_index("Model number / SKU")["CBM Unitario"]
            st.bar_chart(chart_cbm, color="#3fb950", use_container_width=True)
        with g4:
            st.caption("⚡ Lead Time en días (menor = mejor)")
            chart_lead = df_sorted.set_index("Model number / SKU")["Lead Time (días)"]
            st.bar_chart(chart_lead, color="#d29922", use_container_width=True)

        # ── Detalle técnico ────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("""
        <div class="section-header">
            <h3>Detalle de Especificaciones Técnicas</h3>
            <p>Comparación texto vs specs de referencia</p>
        </div>
        """, unsafe_allow_html=True)

        if "Photo/Specs" in df_sorted.columns:
            st.dataframe(
                df_sorted[["Model number / SKU", "Tech Match (%)", "Photo/Specs"]].reset_index(drop=True),
                use_container_width=True,
                height=220,
                column_config={
                    "Tech Match (%)": st.column_config.ProgressColumn(
                        "Tech Match (%)", min_value=0, max_value=100, format="%.1f%%"
                    ),
                    "Photo/Specs": st.column_config.TextColumn("Specs del Proveedor", width="large"),
                }
            )

        # ── Descarga ───────────────────────────────────────────────────────
        st.markdown("---")
        col_d1, col_d2, _ = st.columns([1, 1, 2])
        with col_d1:
            st.download_button(
                "⬇  Descargar Excel",
                data=df_to_excel_bytes(df_sorted[display_cols]),
                file_name="reporte_cotizaciones_scored.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        with col_d2:
            st.download_button(
                "⬇  Descargar CSV",
                data=df_sorted[display_cols].to_csv(index=False).encode("utf-8"),
                file_name="reporte_cotizaciones_scored.csv",
                mime="text/csv",
                use_container_width=True
            )
