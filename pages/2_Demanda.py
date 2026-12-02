"""Página 2 · Pronóstico de demanda y elección de método."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    AMBER,
    CORAL,
    SLATE,
    TEAL,
    callout,
    check_data,
    footer,
    fmt_int,
    fmt_num,
    fmt_pct,
    hero,
    line_color,
    load_csv,
    load_json,
    metric_row,
    setup_page,
    sidebar,
    style_fig,
)

setup_page("Demanda", "📈")
sidebar("demanda")
check_data()

res = load_json()
pron = load_csv("pronostico_resultados.csv")
val = load_csv("pronostico_validacion.csv")

if pron.empty:
    st.error("No se encontró `pronostico_resultados.csv`.")
    st.stop()

plan = pron[pron["conjunto"].eq("plan_noviembre")].copy()
prueba = pron[pron["conjunto"].eq("prueba_ultimas_4")].copy()
plan["semana"] = pd.to_datetime(plan["semana"], errors="coerce")
plan["pronostico_solicitudes"] = pd.to_numeric(plan["pronostico_solicitudes"], errors="coerce")

lineas = list(dict.fromkeys(plan["linea"].tolist()))
metodos = res.get("pronostico", {}).get("metodos_elegidos", {})
demanda_total = int(plan["pronostico_solicitudes"].sum())
tutoria = res.get("tutoria", {}).get("optimo_base", {})
sesiones = sum(tutoria.get("lineas", {}).values()) if tutoria.get("lineas") else 480
faltante = int(tutoria.get("faltante_solicitudes", 0))

chosen_test = prueba.copy()
chosen_test["metodo"] = chosen_test["metodo"].astype(str)
elegido_wape = []
for _, row in chosen_test.iterrows():
    if metodos.get(row["linea"]) == row["metodo"]:
        elegido_wape.append(float(row["wape"]))
wape_elegido = sum(elegido_wape) / len(elegido_wape) if elegido_wape else float("nan")

hero(
    "Página 2 · demanda",
    "Cuatro semanas, tres líneas y una decisión de capacidad",
    "El objetivo es la demanda solicitada, no solo la atendida. Se comparan una referencia ingenua "
    "y una regresión estadística; el método se elige en validación y la prueba solo informa. "
    "La app no reentrena ni cambia el método con la prueba.",
    [
        f"<strong>{fmt_int(demanda_total)}</strong> solicitudes",
        "<strong>4</strong> semanas",
        "MAE/WAPE en validación y prueba",
        f"<strong>{fmt_int(sesiones)}</strong> sesiones asignadas",
    ],
)

metric_row(
    [
        {"label": "Demanda total pronosticada", "value": fmt_int(demanda_total), "delta": "noviembre 2026", "delta_color": "off"},
        {"label": "WAPE en prueba · método elegido", "value": fmt_pct(wape_elegido), "help": "Promedio simple de las tres líneas con el método elegido en validación."},
        {"label": "Semanas pronosticadas", "value": "4", "delta": "02 → 23 nov", "delta_color": "off"},
        {"label": "Capacidad de tutorías", "value": f"{fmt_int(sesiones)}", "delta": "240 h", "delta_color": "off"},
        {"label": "Demanda no atendida", "value": fmt_int(faltante), "delta": f"{fmt_pct(faltante / demanda_total if demanda_total else 0)} de la demanda", "delta_color": "off"},
    ]
)

st.markdown("### Pronóstico por línea")
forecast = px.line(
    plan.sort_values(["linea", "semana"]),
    x="semana",
    y="pronostico_solicitudes",
    color="linea",
    markers=True,
    color_discrete_map={linea: line_color(linea) for linea in lineas},
    labels={"semana": "Semana", "pronostico_solicitudes": "Solicitudes", "linea": ""},
)
forecast.update_traces(line=dict(width=3), marker=dict(size=8))
forecast.update_yaxes(rangemode="tozero")
forecast.update_xaxes(tickformat="%d %b")
style_fig(forecast, 370)
st.plotly_chart(forecast, use_container_width=True, config={"displayModeBar": False})
st.caption("Pronóstico de demanda solicitada. La línea no incorpora capacidad ni liste de espera.")

method_rows = pd.DataFrame(
    [{"Línea": k, "Método elegido": "Naive" if v == "naive" else "Estadístico"} for k, v in metodos.items()]
)
col_m, col_n = st.columns([1, 2], gap="large")
with col_m:
    st.markdown("**Método elegido en validación**")
    st.dataframe(method_rows, hide_index=True, use_container_width=True)
    st.caption("La elección se hizo por MAE/WAPE promedio en validación, no por la prueba.")
with col_n:
    st.markdown("**Lectura de la decisión**")
    st.markdown(
        "La referencia ingenua es difícil de vencer en series cortas. El modelo estadístico solo "
        "se elige cuando aporta una mejora estable en validación. Esto evita presentar un modelo "
        "complejo como superior sin evidencia."
    )

st.markdown("### Validación: MAE por fold")
if not val.empty:
    val = val.copy()
    val["metodo"] = val["metodo"].replace({"naive": "Naive", "estadistico": "Estadístico"})
    val_fig = px.bar(
        val,
        x="fold",
        y="mae",
        color="metodo",
        barmode="group",
        facet_col="linea",
        facet_col_wrap=3,
        text_auto=".2f",
        color_discrete_map={"Naive": SLATE, "Estadístico": TEAL},
        labels={"fold": "Fold", "mae": "MAE (solicitudes)", "metodo": "", "linea": ""},
    )
    val_fig.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
    val_fig.update_xaxes(dtick=1)
    style_fig(val_fig, 390)
    st.plotly_chart(val_fig, use_container_width=True, config={"displayModeBar": False})
    st.caption("Cada fold reserva las últimas semanas de la serie. El método se compara dentro de la validación.")

st.markdown("### Prueba final: MAE y WAPE")
if not prueba.empty:
    prueba = prueba.copy()
    prueba["metodo"] = prueba["metodo"].replace({"naive": "Naive", "estadistico": "Estadístico"})
    left, right = st.columns(2, gap="large")
    with left:
        mae_pivot = prueba.pivot_table(index="linea", columns="metodo", values="mae").reset_index()
        mae_pivot = mae_pivot.rename(columns={"linea": "Línea"})
        st.markdown("**MAE (menor es mejor)**")
        st.dataframe(
            mae_pivot,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Naive": st.column_config.NumberColumn("Naive", format="%.2f"),
                "Estadístico": st.column_config.NumberColumn("Estadístico", format="%.2f"),
            },
        )
    with right:
        wape_pivot = prueba.pivot_table(index="linea", columns="metodo", values="wape").reset_index()
        wape_pivot = wape_pivot.rename(columns={"linea": "Línea"})
        for col in ["Naive", "Estadístico"]:
            if col in wape_pivot.columns:
                wape_pivot[col] = wape_pivot[col] * 100
        st.markdown("**WAPE % (menor es mejor)**")
        st.dataframe(
            wape_pivot,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Naive": st.column_config.NumberColumn("Naive (%)", format="%.1f"),
                "Estadístico": st.column_config.NumberColumn("Estadístico (%)", format="%.1f"),
            },
        )

datos = prueba[prueba["linea"].eq("Datos y Analítica")] if not prueba.empty else pd.DataFrame()
if not datos.empty:
    naive_mae = datos.loc[datos["metodo"].eq("Naive"), "mae"]
    stat_mae = datos.loc[datos["metodo"].eq("Estadístico"), "mae"]
    if not naive_mae.empty and not stat_mae.empty:
        callout(
            "Inestabilidad de selección que no se debe esconder",
            f"En <strong>Datos y Analítica</strong> la validación eligió Naive, pero en prueba el método "
            f"estadístico tuvo menor MAE ({fmt_num(stat_mae.iloc[0], 2)} vs {fmt_num(naive_mae.iloc[0], 2)}) "
            "y menor WAPE. No se cambia el método usando la prueba: se documenta la inestabilidad y se "
            "recomienda revalidar con más folds antes de producción.",
            tone="warn",
        )

callout(
    "Qué habilita este pronóstico",
    f"Con <strong>{fmt_int(demanda_total)}</strong> solicitudes y <strong>{fmt_int(sesiones)}</strong> sesiones "
    f"asignadas, quedan <strong>{fmt_int(faltante)}</strong> solicitudes sin atender. El pronóstico sirve "
    "para dimensionar capacidad y liste de espera; no demuestra que la demanda vaya a ocurrir ni que "
    "la asignación sea causalmente óptima.",
    tone="info",
)

footer()
