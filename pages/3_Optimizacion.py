"""Página 3 · Optimización entera de tutorías y comparación de políticas."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    AMBER,
    CORAL,
    SLATE,
    TEAL,
    VIOLET,
    callout,
    check_data,
    footer,
    fmt_int,
    fmt_num,
    fmt_pct,
    fmt_s,
    fmt_s_signed,
    hero,
    load_csv,
    load_json,
    metric_row,
    mini_card,
    setup_page,
    sidebar,
    style_fig,
)

setup_page("Optimización", "🎯")
check_data()
sidebar("optimizacion")

res = load_json()
tutoria = res.get("tutoria", {})
opt = tutoria.get("optimo_base", {})
opt20 = tutoria.get("optimo_demanda_20", {})
actual = tutoria.get("politica_actual", {})
comp = load_csv("comparacion_politicas.csv")

if not opt or not opt.get("lineas"):
    st.error("No se encontró la optimización en `resumen_resultados.json`.")
    st.stop()

lineas = list(opt["lineas"].keys())
df = pd.DataFrame({"linea": lineas})
df["demanda"] = df["linea"].map(opt.get("demanda", {}))
df["asignado"] = df["linea"].map(opt["lineas"])
df["faltante"] = (df["demanda"] - df["asignado"]).clip(lower=0)
df["cobertura"] = df["asignado"] / df["demanda"]
df["actual"] = df["linea"].map(actual.get("reparada_sesiones", {}))
df["base_sin_reparar"] = df["linea"].map(actual.get("politica_45_33_22_sesiones", {}))
df["demanda_20"] = df["linea"].map(opt20.get("demanda", {}))
df["asignado_20"] = df["linea"].map(opt20.get("lineas", {}))
df["faltante_20"] = (df["demanda_20"] - df["asignado_20"]).clip(lower=0)

sesiones = int(df["asignado"].sum())
horas = float(opt.get("horas", 0))
coste = float(opt.get("coste_S", 0))
margen = float(opt.get("margen_S", 0))
faltante = int(df["faltante"].sum())
demanda_total = int(df["demanda"].sum())
margen_actual = float(actual.get("margen_reparado_S", 0))
mejora_margen = margen - margen_actual

hero(
    "Página 3 · optimización",
    "La capacidad no se inventa: se reasigna",
    "Solución entera de sesiones de tutoría para el 2–29 de noviembre. Se respetan 240 horas, "
    "S/ 12 000 de presupuesto, mínimos por línea y la demanda pronosticada. El escenario +20 % "
    "muestra qué parte del plan queda corta.",
    [
        f"<strong>{fmt_int(sesiones)}</strong> sesiones",
        f"<strong>{fmt_int(horas)} h</strong> / 240 h",
        f"<strong>{fmt_s(coste)}</strong> / S/ 12 000",
        "estado <strong>ÓPTIMO</strong>",
    ],
)

metric_row(
    [
        {"label": "Sesiones asignadas", "value": fmt_int(sesiones), "delta": "30 min por sesión", "delta_color": "off"},
        {"label": "Horas utilizadas", "value": fmt_int(horas), "delta": "capacidad completa", "delta_color": "off"},
        {"label": "Costo de tutorías", "value": fmt_s(coste), "delta": "presupuesto S/ 12 000", "delta_color": "off"},
        {"label": "Margen de tutorías", "value": fmt_s(margen), "delta": f"{fmt_s_signed(mejora_margen)} vs actual", "help": "Diferencia contra la política actual reparada."},
        {"label": "Demanda no atendida", "value": fmt_int(faltante), "delta": "-10 vs actual", "delta_color": "inverse", "help": "Solicitudes que no caben en la capacidad."},
    ]
)

st.markdown("### Cobertura de la demanda")
cover = df.melt(
    id_vars="linea",
    value_vars=["demanda", "asignado"],
    var_name="Serie",
    value_name="Sesiones",
)
cover["Serie"] = cover["Serie"].map({"demanda": "Demanda pronosticada", "asignado": "Sesiones asignadas"})
cover_fig = px.bar(
    cover,
    x="linea",
    y="Sesiones",
    color="Serie",
    barmode="group",
    text_auto=True,
    color_discrete_map={"Demanda pronosticada": "#3A4A61", "Sesiones asignadas": TEAL},
    labels={"linea": "", "Sesiones": "Sesiones", "Serie": ""},
)
cover_fig.update_traces(textposition="outside")
style_fig(cover_fig, 370)
st.plotly_chart(cover_fig, use_container_width=True, config={"displayModeBar": False})
st.caption("La demanda supera la capacidad en Datos y Analítica y Gestión y Liderazgo.")

st.markdown("### Política actual vs optimización")
compare = df.melt(
    id_vars="linea",
    value_vars=["actual", "asignado"],
    var_name="Serie",
    value_name="Sesiones",
)
compare["Serie"] = compare["Serie"].map({"actual": "Actual reparada", "asignado": "Optimización"})
compare_fig = px.bar(
    compare,
    x="linea",
    y="Sesiones",
    color="Serie",
    barmode="group",
    text_auto=True,
    color_discrete_map={"Actual reparada": AMBER, "Optimización": TEAL},
    labels={"linea": "", "Sesiones": "Sesiones", "Serie": ""},
)
compare_fig.update_traces(textposition="outside")
style_fig(compare_fig, 370)
st.plotly_chart(compare_fig, use_container_width=True, config={"displayModeBar": False})

delta = df.assign(delta=df["asignado"] - df["actual"])
callout(
    "Qué cambia exactamente",
    "Frente a la política actual reparada: Datos y Analítica <strong>−66</strong> sesiones, "
    "Gestión y Liderazgo <strong>+22</strong> e Idiomas y Comunicación <strong>+54</strong>. "
    f"El margen sube <strong>{fmt_s(mejora_margen)}</strong> y el faltante baja de 111 a "
    f"<strong>{fmt_int(faltante)}</strong>. No se añaden horas ni presupuesto: solo se reasigna.",
    tone="ok",
)

st.markdown("### Escenario de demanda +20 %")
scenario = df.melt(
    id_vars="linea",
    value_vars=["faltante", "faltante_20"],
    var_name="Escenario",
    value_name="Sesiones no atendidas",
)
scenario["Escenario"] = scenario["Escenario"].map({"faltante": "Base", "faltante_20": "Demanda +20 %"})
scenario_fig = px.bar(
    scenario,
    x="linea",
    y="Sesiones no atendidas",
    color="Escenario",
    barmode="group",
    text_auto=True,
    color_discrete_map={"Base": TEAL, "Demanda +20 %": CORAL},
    labels={"linea": "", "Sesiones no atendidas": "Sesiones no atendidas", "Escenario": ""},
)
scenario_fig.update_traces(textposition="outside")
style_fig(scenario_fig, 360)
st.plotly_chart(scenario_fig, use_container_width=True, config={"displayModeBar": False})
st.caption(
    f"El faltante total pasa de {fmt_int(faltante)} a "
    f"{fmt_int(df['faltante_20'].sum())} sesiones. La restricción activa es la capacidad, no el presupuesto."
)

st.markdown("### Detalle por línea")
detail = df.assign(
    cobertura_pct=df["cobertura"] * 100,
    delta_vs_actual=df["asignado"] - df["actual"],
).rename(
    columns={
        "linea": "Línea",
        "demanda": "Demanda base",
        "asignado": "Asignado base",
        "cobertura_pct": "Cobertura (%)",
        "faltante": "Faltante base",
        "demanda_20": "Demanda +20 %",
        "faltante_20": "Faltante +20 %",
        "delta_vs_actual": "Δ vs actual",
    }
)
st.dataframe(
    detail[["Línea", "Demanda base", "Asignado base", "Cobertura (%)", "Faltante base", "Demanda +20 %", "Faltante +20 %", "Δ vs actual"]],
    hide_index=True,
    use_container_width=True,
    column_config={
        "Cobertura (%)": st.column_config.ProgressColumn("Cobertura (%)", min_value=0, max_value=100, format="%.1f %%"),
        "Δ vs actual": st.column_config.NumberColumn("Δ vs actual", format="%+d"),
    },
)

st.markdown("### Comparación completa de políticas")
if not comp.empty:
    show_comp = comp.copy()
    show_comp.columns = ["Indicador", "Política actual reparada", "Optimización propuesta"]
    st.dataframe(
        show_comp,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Política actual reparada": st.column_config.NumberColumn("Política actual reparada", format="%.2f"),
            "Optimización propuesta": st.column_config.NumberColumn("Optimización propuesta", format="%.2f"),
        },
    )
else:
    st.warning("No se encontró `comparacion_politicas.csv`.")

st.markdown("### Restricciones del modelo")
c1, c2, c3, c4 = st.columns(4, gap="medium")
c1.markdown(mini_card("Capacidad", "240 h"), unsafe_allow_html=True)
c2.markdown(mini_card("Presupuesto", "S/ 12 000"), unsafe_allow_html=True)
c3.markdown(mini_card("Mínimo por línea", "72 sesiones"), unsafe_allow_html=True)
c4.markdown(mini_card("Máximo por línea", "Demanda pronosticada"), unsafe_allow_html=True)

callout(
    "Límites de la optimización",
    "El resultado es un óptimo determinista bajo supuestos de margen y demanda. No incorpora "
    "incertidumbre, costos fijos, preferencias de horario ni restricciones de docentes. La app muestra "
    "el resultado guardado; no vuelve a resolver el MILP ni permite modificar los parámetros en vivo.",
    tone="warn",
)

footer()
