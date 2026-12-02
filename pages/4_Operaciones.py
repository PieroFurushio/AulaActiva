"""Página 4 · Operaciones, calidad, sesgo y gobierno de datos."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    AMBER,
    CORAL,
    DATA,
    SLATE,
    TEAL,
    callout,
    check_data,
    empty_file_warning,
    footer,
    fmt_int,
    fmt_num,
    fmt_pct,
    hero,
    load_csv,
    load_json,
    metric_row,
    setup_page,
    sidebar,
    style_fig,
)

setup_page("Operaciones y gobierno", "🛡️")
sidebar("operaciones")
check_data()

res = load_json()
control = pd.DataFrame(res.get("control", []))
anomalias = res.get("anomalias", {})
documentos = load_csv("documentos_versiones.csv")
subgrupos = load_csv("auditoria_subgrupos.csv")
shap = load_csv("shap_variables.csv")
controles_recepcion = load_csv("controles_recepcion.csv")

hero(
    "Página 4 · operaciones y gobierno",
    "Señales para revisar, no para automatizar",
    "Cartas de control de primera respuesta, anomalías de registro, auditoría de subgrupos y "
    "gobierno documental. Las alertas son señales preliminares: la base de control todavía no "
    "demuestra estabilidad y ninguna acción sobre personas debe ejecutarse sin revisión.",
    [
        "<strong>3</strong> cartas X̄",
        "<strong>280</strong> duplicados exactos",
        "<strong>42</strong> respuestas > 120 min",
        "5 documentos · 1 reemplazado",
    ],
)

tab_control, tab_sesgo, tab_gobierno = st.tabs(
    ["📉 Control operativo", "🔍 Calidad y sesgo", "🏛️ Gobierno y normas"]
)

with tab_control:
    st.markdown("### Carta de control · tiempo de primera respuesta")
    if control.empty:
        st.warning("No hay resultados de control en `resumen_resultados.json`.")
    else:
        control = control.copy()
        lineas_control = control["linea"].tolist()
        seleccion = st.selectbox("Línea académica", lineas_control, key="control_linea")
        idx = lineas_control.index(seleccion) + 1
        fila = control[control["linea"].eq(seleccion)].iloc[0]
        carta = load_csv(f"carta_control_{idx}.csv")

        metric_row(
            [
                {"label": "Alertas 2026", "value": fmt_int(fila["alertas_2026"]), "delta": f"de {fmt_int(fila['semanas_vigiladas'])} semanas", "delta_color": "off"},
                {"label": "Alertas últimas 4 semanas", "value": fmt_int(fila["alertas_ultimas_4"]), "help": "Señal reciente para revisión operativa."},
                {"label": "Alertas en periodo base", "value": fmt_int(fila["alertas_base"]), "delta": "base no estable" if not bool(fila["base_preliminar_estable"]) else "base estable", "delta_color": "off", "help": "Si la base tiene alertas, los límites son preliminares."},
                {"label": "Media base", "value": f"{fmt_num(fila['media_base_min'], 1)} min", "delta": f"σ = {fmt_num(fila['desv_base_min'], 1)}", "delta_color": "off"},
            ]
        )

        if carta.empty:
            st.warning(f"No se encontró `carta_control_{idx}.csv`.")
        else:
            carta = carta.copy()
            carta["week"] = pd.to_datetime(carta["week"], errors="coerce")
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    x=carta["week"], y=carta["lcs"], name="LCS",
                    line=dict(color=CORAL, width=1, dash="dash"),
                    hovertemplate="LCS: %{y:.1f} min<extra></extra>",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=carta["week"], y=carta["lci"], name="LCI",
                    line=dict(color=CORAL, width=1, dash="dash"),
                    fill="tonexty", fillcolor="rgba(232,96,96,.07)",
                    hovertemplate="LCI: %{y:.1f} min<extra></extra>",
                )
            )
            fig.add_trace(
                go.Scatter(
                    x=carta["week"], y=carta["media_min"], name="Media semanal",
                    line=dict(color=TEAL, width=2.4),
                    hovertemplate="%{x|%d %b %Y}<br>Media: %{y:.1f} min<extra></extra>",
                )
            )
            fuera = carta[carta["fuera"].eq(True)]
            if not fuera.empty:
                fig.add_trace(
                    go.Scatter(
                        x=fuera["week"], y=fuera["media_min"], mode="markers", name="Fuera de control",
                        marker=dict(color=CORAL, size=11, symbol="diamond", line=dict(color="white", width=1)),
                        hovertemplate="%{x|%d %b %Y}<br>Alerta: %{y:.1f} min<extra></extra>",
                    )
                )
            fig.add_hline(
                y=float(fila["media_base_min"]), line_dash="dot", line_color=SLATE,
                annotation_text="Media base", annotation_position="bottom right",
            )
            fig.update_layout(hovermode="x unified")
            fig.update_yaxes(title="Minutos")
            style_fig(fig, 420)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.caption(
                "Límites calculados con las primeras 40 semanas de 2025. "
                "Una señal indica revisión humana; no prueba una falla ni autoriza una acción automática."
            )

        st.markdown("**Resumen de las tres líneas**")
        resumen_control = control.rename(
            columns={
                "linea": "Línea",
                "alertas_base": "Alertas base",
                "base_preliminar_estable": "Base estable",
                "semanas_base": "Semanas base",
                "media_base_min": "Media base (min)",
                "desv_base_min": "σ base (min)",
                "alertas_2026": "Alertas 2026",
                "semanas_vigiladas": "Semanas vigiladas",
                "alertas_ultimas_4": "Alertas últimas 4",
            }
        )
        st.dataframe(resumen_control, hide_index=True, use_container_width=True)
        callout(
            "La base todavía no es estable",
            "Las tres líneas registran alertas dentro del periodo base (1, 1 y 2). Por eso los límites "
            "son preliminares y la carta no debe operar como alarma automática. El protocolo exige "
            "investigar la causa, reconstruir una base validada y documentar la decisión antes de producción.",
            tone="warn",
        )

    st.markdown("### Anomalías de registro")
    metric_row(
        [
            {"label": "Duplicados exactos", "value": fmt_int(anomalias.get("sesiones_estudio_exactamente_duplicadas_mismo_dia_min", 0)), "help": "Mismo cliente, día, tipo y minutos."},
            {"label": "Estudios > 24 h", "value": fmt_int(anomalias.get("estudios_mayores_24_horas", 0)), "help": "Valores imposibles para una sesión de estudio."},
            {"label": "Primera respuesta > 120 min", "value": fmt_int(anomalias.get("tiempo_primera_respuesta_mayor_120_min", 0)), "help": "Eventos operativos fuera del objetivo."},
            {"label": "Referencias no asociadas", "value": fmt_int(anomalias.get("referencias_operaciones_no_asociadas", 0)), "delta": "integridad referencial", "delta_color": "off"},
        ]
    )
    callout(
        "Qué hacer con las anomalías",
        "No se eliminan automáticamente: se envían a cuarentena, se rastrea la fuente de ingesta y se "
        "corrige con bitácora. Los duplicados y los estudios mayores a 24 horas pueden inflar la "
        "actividad y, con ello, el riesgo o la demanda. La corrección debe quedar versionada.",
        tone="info",
    )

with tab_sesgo:
    st.markdown("### Auditoría de subgrupos")
    if subgrupos.empty:
        st.warning("No se encontró `auditoria_subgrupos.csv`.")
    else:
        dimensiones = subgrupos["dimension"].dropna().unique().tolist()
        dim = st.selectbox("Dimensión", dimensiones, key="subgroup_dim")
        parte = subgrupos[subgrupos["dimension"].eq(dim)].copy()
        chart = px.bar(
            parte,
            x="grupo",
            y="recall",
            color="limitacion",
            text=parte["n"].astype(str),
            labels={"grupo": "", "recall": "Recall", "limitacion": "Limitación"},
            color_discrete_sequence=[TEAL, AMBER, CORAL],
        )
        chart.update_yaxes(tickformat=".0%")
        chart.update_traces(textposition="outside")
        style_fig(chart, 350)
        st.plotly_chart(chart, use_container_width=True, config={"displayModeBar": False})
        st.caption("El número sobre la barra es `n` del subgrupo. Los grupos con menos de 30 casos no permiten conclusiones firmes.")

        display_sub = parte.rename(
            columns={
                "dimension": "Dimensión",
                "grupo": "Grupo",
                "n": "n",
                "positivos": "Positivos",
                "negativos": "Negativos",
                "tp": "TP",
                "fp": "FP",
                "recall": "Recall",
                "fpr": "FPR",
                "cobertura_contacto": "Cobertura",
                "limitacion": "Limitación",
            }
        )
        st.dataframe(
            display_sub[["Grupo", "n", "Positivos", "Negativos", "TP", "FP", "Recall", "FPR", "Cobertura", "Limitación"]],
            hide_index=True,
            use_container_width=True,
            column_config={
                "Recall": st.column_config.NumberColumn("Recall", format="%.3f"),
                "FPR": st.column_config.NumberColumn("FPR", format="%.3f"),
                "Cobertura": st.column_config.NumberColumn("Cobertura", format="%.3f"),
            },
        )
        callout(
            "Lectura de equidad",
            "La auditoría reporta denominadores y advierte inestabilidad cuando hay menos de 30 registros "
            "o pocos positivos/negativos. No se declara ausencia de sesgo: solo se documenta qué subgrupos "
            "no permiten una conclusión robusta con esta muestra.",
            tone="warn",
        )

    st.markdown("### Contribuciones del modelo (SHAP)")
    if shap.empty:
        st.warning("No se encontró `shap_variables.csv`.")
    else:
        shap_plot = shap.sort_values("shap_abs_medio", ascending=True).tail(10)
        shap_fig = px.bar(
            shap_plot,
            x="shap_abs_medio",
            y="variable",
            orientation="h",
            text_auto=".3f",
            color="shap_abs_medio",
            color_continuous_scale=["#1E3151", TEAL],
            labels={"shap_abs_medio": "SHAP medio absoluto", "variable": ""},
        )
        shap_fig.update_layout(coloraxis_showscale=False)
        style_fig(shap_fig, 380, legend=False)
        st.plotly_chart(shap_fig, use_container_width=True, config={"displayModeBar": False})
        st.caption("SHAP mide contribución al modelo, no causalidad ni ausencia de sesgo.")
        shap_png = DATA / "shap.png"
        if shap_png.exists():
            st.image(str(shap_png), caption="Gráfico SHAP exportado por el notebook.", use_container_width=True)

with tab_gobierno:
    st.markdown("### Versiones documentales")
    if documentos.empty:
        st.warning("No se encontró `documentos_versiones.csv`.")
    else:
        docs_show = documentos.rename(
            columns={
                "doc_id": "Documento",
                "titulo": "Título",
                "version": "Versión",
                "fecha_vigencia": "Vigencia",
                "estado": "Estado",
                "fuente_o_responsable": "Responsable",
            }
        )
        st.dataframe(docs_show, hide_index=True, use_container_width=True)
        st.caption(
            "El asistente solo debe usar registros `vigente`. AA-DOC-03 v1.0 está reemplazada por v1.2."
        )

    st.markdown("### Responsabilidades propuestas")
    roles = pd.DataFrame(
        [
            ["Propietario de datos", "Gerencia de AulaActiva", "Finalidad, legitimación, acceso y aprobación de uso"],
            ["Calidad de datos", "Calidad / Operaciones", "Contrato de datos, integridad, duplicados y cuarentena"],
            ["Responsable técnico", "Equipo de Analítica", "Pipelines, parámetros, monitoreo y versiones del modelo"],
            ["Responsable del negocio", "Coordinación Académica y Atención al Usuario", "Aceptación de tutorías, supervisión y alertas"],
            ["Revisión de privacidad", "Área legal o responsable designado", "Matriz normativa, retención y autorización de tratamiento"],
        ],
        columns=["Rol", "Responsable funcional", "Evidencia y decisión que custodia"],
    )
    st.dataframe(roles, hide_index=True, use_container_width=True)

    st.markdown("### Protocolo ante alertas")
    protocolo = pd.DataFrame(
        [
            ["Media semanal fuera de LCS/LCI", "Coordinación de Atención al Usuario", "Revisar registros, carga y causa; abrir incidencia", "48 horas"],
            ["Duplicados o estudio > 24 h", "Calidad de Datos", "Cuarentena, rastreo de origen y corrección con bitácora", "2 días hábiles"],
            ["Base de control inestable", "Analítica y Operaciones", "Suspender alertas automáticas y reestimar límites", "Antes del despliegue"],
            ["Contacto sin consentimiento", "Comercial y Privacidad", "Bloquear, registrar incidente y verificar exclusión", "Inmediato"],
        ],
        columns=["Condición", "Responsable", "Acción documentada", "Plazo propuesto"],
    )
    st.dataframe(protocolo, hide_index=True, use_container_width=True)

    st.markdown("### Criterios de aceptación")
    criterios = pd.DataFrame(
        [
            ["Ocho tablas recibidas con controles", "Parcial", "`controles_recepcion.csv` está vacío en esta corrida"],
            ["Particiones sin clientes compartidos", "Cumple", "`clientes_disjuntos = true`"],
            ["Prueba no usada para elegir umbral", "Cumple", "Umbral 0,08 elegido en validación"],
            ["Sin contacto a personas sin consentimiento", "Cumple", "177 contactos, todos con consentimiento"],
            ["Estado del solver y límites visibles", "Cumple", "ÓPTIMO, 240 h y S/ 12 000"],
            ["Cartas con base estable", "No cumple", "1/1/2 alertas en el periodo base"],
            ["32 consultas SQL y 20 documentales comparadas", "Cumple", "32/32 y 20/20, con fuentes y abstenciones"],
        ],
        columns=["Criterio", "Estado", "Evidencia / límite"],
    )
    st.dataframe(criterios, hide_index=True, use_container_width=True)

    if controles_recepcion.empty:
        empty_file_warning("controles_recepcion.csv")
        st.caption(
            "No se imputan controles de recepción que el notebook no exportó en esta corrida. "
            "La ficha de trazabilidad muestra las ocho tablas y sus volúmenes, pero no reemplaza el contrato de datos."
        )

    with st.expander("Matriz normativa y linaje (resumen)"):
        normas = pd.DataFrame(
            [
                ["Ley N.° 29733", "Protección de datos personales", "Finalidad, accesos, derechos y base de tratamiento"],
                ["DS N.° 016-2024-JUS", "Reglamento vigente desde 31-03-2025", "Revisar políticas, seguridad y conservación"],
                ["Ley N.° 31814", "Promueve el uso de IA", "Principios de IA responsable y transparencia"],
                ["DS N.° 115-2025-PCM", "Reglamento de la Ley 31814", "Riesgo, obligaciones y supervisión humana"],
                ["Reglamento UE 2024/1689", "Sin nexo territorial identificado", "Reevaluar solo si se ofrece servicio en la UE"],
            ],
            columns=["Fuente", "Alcance", "Control propuesto"],
        )
        st.dataframe(normas, hide_index=True, use_container_width=True)
        st.markdown(
            "**Linaje:** CSV originales → recepción y contrato → limpieza temporal → variables RFM/CLV/riesgo → "
            "modelo, optimización y control → decisión supervisada → aprobación de negocio y consentimiento → "
            "ejecución con bitácora.\n\n"
            "**Retención:** el plazo exacto está pendiente de definición por el responsable y la revisión legal. "
            "No se atribuye a la ley un plazo inventado. Los extractos deben ser seudonimizados y limitados a lo necesario."
        )

footer()
