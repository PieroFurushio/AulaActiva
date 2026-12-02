"""Página 1 · Cartera, riesgo de churn y política de contacto."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    AMBER,
    CORAL,
    DATA,
    NAVY,
    SLATE,
    TEAL,
    VIOLET,
    callout,
    check_data,
    fmt_int,
    fmt_num,
    fmt_pct,
    fmt_s,
    footer,
    hero,
    load_csv,
    load_json,
    metric_row,
    setup_page,
    sidebar,
    style_fig,
)

setup_page("Cartera y churn", "👥")
check_data()
sidebar("cartera")

res = load_json()
cartera = load_csv("cartera_nov_con_riesgo.csv")
contactos = load_csv("contactos_propuestos_002.csv")
umbral_validado = float(res.get("churn", {}).get("umbral", 0.08))

if cartera.empty:
    st.error("No se encontró `cartera_nov_con_riesgo.csv`.")
    st.stop()

hero(
    "Página 1 · cartera y churn",
    "Quién está en riesgo y quién puede ser contactado",
    "Explora la cartera de noviembre, ajusta el umbral como ejercicio de sensibilidad y descarga "
    "solo el extracto seudonimizado que necesitas. El umbral de referencia (0,08) se eligió en "
    "validación; la app no lo reoptimiza con la prueba.",
    [
        f"<strong>{fmt_int(len(cartera))}</strong> elegibles",
        f"<strong>{fmt_int(cartera['consentimiento_contacto'].sum())}</strong> con consentimiento",
        "modelo <strong>XGBoost</strong>",
        "umbral validado <strong>0,08</strong>",
    ],
)

with st.expander("Filtros de cartera", expanded=True):
    f1, f2, f3, f4 = st.columns([1.1, 1.1, 1.1, 1.45], gap="medium")
    regiones = f1.multiselect("Región", sorted(cartera["region"].dropna().unique()), placeholder="Todas")
    canales = f2.multiselect("Canal", sorted(cartera["canal"].dropna().unique()), placeholder="Todos")
    segmentos = f3.multiselect(
        "Segmento", ["Básico", "Plus", "Pro"], placeholder="Todos"
    )
    consentimiento = f4.radio(
        "Consentimiento",
        ["Todos", "Con consentimiento", "Sin consentimiento"],
        horizontal=True,
    )
    umbral = st.slider(
        "Umbral de riesgo para esta vista",
        min_value=0.02,
        max_value=0.60,
        value=float(umbral_validado),
        step=0.01,
        format="%.2f",
        help="Mover el umbral es un análisis de sensibilidad; no vuelve a seleccionar el modelo.",
    )
    st.caption(
        f"Umbral validado: **{fmt_num(umbral_validado, 2)}**. "
        "La selección original usó exclusivamente validación y valor neto esperado."
    )

vista = cartera.copy()
if regiones:
    vista = vista[vista["region"].isin(regiones)]
if canales:
    vista = vista[vista["canal"].isin(canales)]
if segmentos:
    vista = vista[vista["segmento"].isin(segmentos)]
if consentimiento == "Con consentimiento":
    vista = vista[vista["consentimiento_contacto"].eq(1)]
elif consentimiento == "Sin consentimiento":
    vista = vista[vista["consentimiento_contacto"].eq(0)]

vista["alto_riesgo"] = vista["p_churn"] >= umbral
vista["contactable"] = vista["alto_riesgo"] & vista["consentimiento_contacto"].eq(1)
vista["neto_unitario"] = vista["p_churn"] * 0.02 * vista["clv_6m"] - 1
vista["neto_positivo"] = vista["neto_unitario"].gt(0) & vista["consentimiento_contacto"].eq(1)

if vista.empty:
    st.warning("No hay registros con los filtros seleccionados. Amplía la selección.")
    st.stop()

n_vista = len(vista)
n_alto = int(vista["alto_riesgo"].sum())
n_contactable = int(vista["contactable"].sum())
n_neto = int(vista["neto_positivo"].sum())
clv_riesgo = float(vista.loc[vista["alto_riesgo"], "clv_6m"].sum())

metric_row(
    [
        {"label": "Clientes en la vista", "value": fmt_int(n_vista), "delta": f"{fmt_pct(n_vista / len(cartera))} de la cartera", "delta_color": "off"},
        {"label": "Alto riesgo", "value": fmt_int(n_alto), "delta": fmt_pct(n_alto / n_vista), "delta_color": "off"},
        {"label": "Tasa de alto riesgo", "value": fmt_pct(n_alto / n_vista), "help": "Proporción de la vista que supera el umbral elegido."},
        {"label": "Contactables de alto riesgo", "value": fmt_int(n_contactable), "help": "Alto riesgo y consentimiento=1."},
        {"label": "Con valor neto > 0", "value": fmt_int(n_neto), "help": "p × 2 % × CLV − S/ 1 > 0, solo con consentimiento."},
        {"label": "CLV 6m en riesgo", "value": fmt_s(clv_riesgo), "help": "Suma de CLV de quienes superan el umbral; no es pérdida esperada."},
    ]
)

st.markdown("### Distribución del riesgo")
chart_a, chart_b = st.columns([1.65, 1], gap="large")
with chart_a:
    hist = px.histogram(
        vista,
        x="p_churn",
        color="segmento",
        nbins=42,
        barmode="overlay",
        opacity=0.82,
        category_orders={"segmento": ["Básico", "Plus", "Pro"]},
        color_discrete_map={"Básico": TEAL, "Plus": AMBER, "Pro": VIOLET},
        labels={"p_churn": "Score de churn", "segmento": "Segmento", "count": "Clientes"},
    )
    hist.add_vline(
        x=umbral,
        line_width=2,
        line_dash="dash",
        line_color=CORAL,
        annotation_text=f"Umbral {fmt_num(umbral, 2)}",
        annotation_position="top right",
    )
    hist.update_xaxes(tickformat=".0%")
    style_fig(hist, 370)
    st.plotly_chart(hist, use_container_width=True, config={"displayModeBar": False})
    st.caption("El score se usa para priorizar; no hay calibración de probabilidad demostrada.")

with chart_b:
    consent_counts = (
        vista["consentimiento_contacto"]
        .map({1: "Con consentimiento", 0: "Sin consentimiento"})
        .value_counts()
        .rename_axis("Estado")
        .reset_index(name="Clientes")
    )
    donut = px.pie(
        consent_counts,
        names="Estado",
        values="Clientes",
        hole=0.62,
        color="Estado",
        color_discrete_map={"Con consentimiento": TEAL, "Sin consentimiento": "#3A4A61"},
    )
    donut.update_traces(textinfo="percent", textfont_size=13)
    donut.update_layout(showlegend=True, legend_title_text="")
    style_fig(donut, 370)
    st.plotly_chart(donut, use_container_width=True, config={"displayModeBar": False})
    st.caption("La base de contacto se restringe a quienes autorizaron comunicaciones.")

st.markdown("### Riesgo por segmento, región y canal")
row2_a, row2_b = st.columns(2, gap="large")
with row2_a:
    box = px.box(
        vista,
        x="segmento",
        y="p_churn",
        color="segmento",
        points="outliers",
        category_orders={"segmento": ["Básico", "Plus", "Pro"]},
        color_discrete_map={"Básico": TEAL, "Plus": AMBER, "Pro": VIOLET},
        labels={"segmento": "", "p_churn": "Score de churn"},
    )
    box.update_layout(showlegend=False)
    box.update_yaxes(tickformat=".0%")
    style_fig(box, 330, legend=False)
    st.plotly_chart(box, use_container_width=True, config={"displayModeBar": False})

with row2_b:
    by_region = (
        vista.groupby("region", as_index=False)
        .agg(clientes=("id_cliente", "size"), alto=("alto_riesgo", "sum"))
    )
    by_region["tasa"] = by_region["alto"] / by_region["clientes"]
    bars = px.bar(
        by_region,
        x="region",
        y="alto",
        text="alto",
        color="tasa",
        color_continuous_scale=["#1E3151", TEAL],
        labels={"region": "", "alto": "Alto riesgo", "tasa": "Tasa"},
    )
    bars.update_traces(textposition="outside")
    bars.update_coloraxes(colorbar_tickformat=".0%")
    style_fig(bars, 330, legend=False)
    st.plotly_chart(bars, use_container_width=True, config={"displayModeBar": False})

heat = vista.pivot_table(
    index="canal", columns="segmento", values="p_churn", aggfunc="mean"
).reindex(columns=["Básico", "Plus", "Pro"]).fillna(0)
heat_fig = px.imshow(
    heat,
    text_auto=".1%",
    aspect="auto",
    color_continuous_scale="Teal",
    labels={"x": "Segmento", "y": "Canal", "color": "Score medio"},
)
heat_fig.update_layout(coloraxis_colorbar_tickformat=".0%")
style_fig(heat_fig, 320, legend=False)
st.plotly_chart(heat_fig, use_container_width=True, config={"displayModeBar": False})
st.caption("Score medio por canal y segmento. Las celdas pequeñas deben leerse con cautela.")

st.markdown("### Lista priorizada y contactos propuestos")
top = (
    vista.sort_values(["p_churn", "clv_6m"], ascending=[False, False])
    .head(25)
    .copy()
)
top_show = top.rename(
    columns={
        "id_cliente": "ID",
        "region": "Región",
        "canal": "Canal",
        "segmento": "Segmento",
        "consentimiento_contacto": "Consent.",
        "p_churn": "Riesgo",
        "clv_6m": "CLV 6m (S/)",
        "neto_unitario": "Neto unitario (S/)",
        "area_preferida": "Área preferida",
    }
)
st.dataframe(
    top_show[["ID", "Región", "Canal", "Segmento", "Consent.", "Riesgo", "CLV 6m (S/)", "Neto unitario (S/)", "Área preferida"]],
    hide_index=True,
    use_container_width=True,
    height=390,
    column_config={
        "Riesgo": st.column_config.ProgressColumn("Riesgo", min_value=0.0, max_value=1.0, format="%.3f"),
        "CLV 6m (S/)": st.column_config.NumberColumn("CLV 6m (S/)", format="%.0f"),
        "Neto unitario (S/)": st.column_config.NumberColumn("Neto unitario (S/)", format="%.2f"),
        "Consent.": st.column_config.CheckboxColumn("Consent."),
    },
)

download = vista.drop(columns=["alto_riesgo", "contactable", "neto_positivo"]).to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Descargar vista filtrada (CSV)",
    data=download,
    file_name="cartera_vista_filtrada.csv",
    mime="text/csv",
    help="Extracto seudonimizado, solo con las columnas visibles.",
)

if not contactos.empty:
    contactos_show = contactos.copy()
    contactos_show["neto_unitario"] = contactos_show["p_churn"] * 0.02 * contactos_show["clv_6m"] - 1
    contactos_show = contactos_show.rename(
        columns={
            "id_cliente": "ID",
            "p_churn": "Riesgo",
            "clv_6m": "CLV 6m (S/)",
            "neto_unitario": "Neto unitario (S/)",
            "consentimiento_contacto": "Consent.",
        }
    )
    with st.expander(f"Contactos propuestos con valor neto positivo · {len(contactos_show)} personas"):
        st.caption(
            "Lista cerrada del notebook para un efecto incremental del 2 %. "
            "Todas las personas tienen consentimiento. No es una autorización de envío automático."
        )
        st.dataframe(
            contactos_show.head(40),
            hide_index=True,
            use_container_width=True,
            column_config={
                "Riesgo": st.column_config.ProgressColumn("Riesgo", min_value=0.0, max_value=1.0, format="%.3f"),
                "CLV 6m (S/)": st.column_config.NumberColumn("CLV 6m (S/)", format="%.0f"),
                "Neto unitario (S/)": st.column_config.NumberColumn("Neto unitario (S/)", format="%.2f"),
                "Consent.": st.column_config.CheckboxColumn("Consent."),
            },
        )
        st.download_button(
            "Descargar contactos propuestos (CSV)",
            data=contactos_show.to_csv(index=False).encode("utf-8-sig"),
            file_name="contactos_propuestos_002.csv",
            mime="text/csv",
        )

callout(
    "Cómo leer esta página",
    "El umbral es una decisión de negocio, no solo un parámetro. Al bajarlo se contacta a más personas "
    "y se capturan más positivos, pero también aumentan los falsos positivos y el costo. La vista no "
    "incluye una estimación causal: el efecto del 2 % es un supuesto de simulación. Cualquier envío "
    "requiere validación de consentimiento, revisión humana y, idealmente, un experimento controlado.",
    tone="info",
)

footer()
