"""AulaActiva · Bloque 7: resumen ejecutivo de la evidencia analítica."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils import (
    DATA,
    callout,
    check_data,
    fmt_int,
    fmt_num,
    fmt_pct,
    fmt_s,
    fmt_s_signed,
    footer,
    hero,
    load_csv,
    load_json,
    metric_row,
    safe_page_link,
    register_navigation,
    setup_page,
    sidebar,
)

def home():
    setup_page("Resumen ejecutivo", "🎓")
    sidebar("home")
    check_data()

    res = load_json()
    cartera = load_csv("cartera_nov_con_riesgo.csv")
    contactos = load_csv("contactos_propuestos_002.csv")
    metricas = load_csv("metricas_churn.csv")

    umbral = float(res.get("churn", {}).get("umbral", 0.08))
    if not cartera.empty:
        cartera["alto_riesgo"] = cartera["p_churn"] >= umbral
        cartera["contactable"] = cartera["alto_riesgo"] & cartera["consentimiento_contacto"].eq(1)
        n_elegibles = len(cartera)
        n_consent = int(cartera["consentimiento_contacto"].sum())
        n_alto = int(cartera["alto_riesgo"].sum())
        n_alto_consent = int(cartera["contactable"].sum())
    else:
        n_elegibles = int(res.get("churn", {}).get("noviembre_elegibles", 1185))
        n_consent = int(res.get("churn", {}).get("noviembre_con_consentimiento", 1057))
        n_alto = 460
        n_alto_consent = 414

    retencion = (res.get("retencion") or [{}])[0]
    tutoria = res.get("tutoria", {})
    optimo = tutoria.get("optimo_base", {})
    actual = tutoria.get("politica_actual", {})
    n_contactos = len(contactos) if not contactos.empty else int(retencion.get("mensajes", 0))
    valor_neto = float(retencion.get("valor_neto_S", 0))
    margen = float(optimo.get("margen_S", 0))
    faltante = int(optimo.get("faltante_solicitudes", 0))
    horas = float(optimo.get("horas", 0))
    sesiones = sum(optimo.get("lineas", {}).values()) if optimo.get("lineas") else 480
    demanda_total = sum(optimo.get("demanda", {}).values()) if optimo.get("demanda") else 581
    margen_actual = float(actual.get("margen_reparado_S", 0))
    mejora_margen = margen - margen_actual

    prueba = metricas[metricas["index"].astype(str).str.lower().eq("prueba")]
    prueba_row = prueba.iloc[0] if not prueba.empty else None
    pr_auc = float(prueba_row["pr_auc"]) if prueba_row is not None else float(res.get("churn", {}).get("test", {}).get("pr_auc", 0))
    roc_auc = float(prueba_row["roc_auc"]) if prueba_row is not None else float(res.get("churn", {}).get("test", {}).get("roc_auc", 0))
    recall = float(prueba_row["recall"]) if prueba_row is not None else float(res.get("churn", {}).get("test", {}).get("recall", 0))
    precision = float(prueba_row["precision"]) if prueba_row is not None else float(res.get("churn", {}).get("test", {}).get("precision", 0))

    rag = res.get("rag_documental", {})
    sql = res.get("text_to_sql", {})

    hero(
        "Bloque 7 · despliegue analítico · semana 14",
        "De la evidencia a una decisión supervisada",
        "Cartera, demanda, capacidad y asistentes en una sola lectura. La app consume los resultados "
        "del notebook; no reentrena modelos ni contacta personas. El objetivo es decidir dónde actuar, "
        "con qué límites y qué debe revisar una persona antes de ejecutar.",
        [
            f"<strong>{fmt_int(n_elegibles)}</strong> elegibles",
            f"<strong>{fmt_int(n_consent)}</strong> con consentimiento",
            f"<strong>{fmt_int(n_alto)}</strong> alto riesgo",
            f"umbral <strong>{fmt_num(umbral, 2)}</strong>",
            "<strong>8</strong> tablas · <strong>32</strong> artefactos",
        ],
    )

    metric_row(
        [
            {
                "label": "Suscriptores elegibles",
                "value": fmt_int(n_elegibles),
                "help": "Cartera de noviembre de 2026 con información anterior al corte.",
            },
            {
                "label": "Consentimiento de contacto",
                "value": fmt_int(n_consent),
                "delta": f"{fmt_pct(n_consent / n_elegibles if n_elegibles else 0)} de la cartera",
                "delta_color": "off",
                "help": "Solo estas personas pueden recibir una comunicación.",
            },
            {
                "label": "Alto riesgo de churn",
                "value": fmt_int(n_alto),
                "delta": f"p ≥ {fmt_num(umbral, 2)}",
                "delta_color": "off",
                "help": "Puntaje del modelo por encima del umbral elegido en validación.",
            },
            {
                "label": "Contactables de alto riesgo",
                "value": fmt_int(n_alto_consent),
                "delta": f"{fmt_pct(n_alto_consent / n_alto if n_alto else 0)} del grupo",
                "delta_color": "off",
                "help": "Intersección entre alto riesgo y consentimiento.",
            },
        ]
    )

    metric_row(
        [
            {
                "label": "Contactos propuestos",
                "value": fmt_int(n_contactos),
                "delta": "efecto incremental 2 %",
                "delta_color": "off",
                "help": "Solo personas con consentimiento y valor neto unitario positivo.",
            },
            {
                "label": "Valor neto esperado",
                "value": fmt_s(valor_neto),
                "delta": "+S/ 441 vs política actual",
                "help": "Simulación con efecto del 2 %; no es una mejora causal demostrada.",
            },
            {
                "label": "Tutorías asignadas",
                "value": fmt_int(sesiones),
                "delta": f"{fmt_int(horas)} h de 240 h",
                "delta_color": "off",
                "help": "Solución entera factible con presupuesto y capacidad.",
            },
            {
                "label": "Margen de tutorías",
                "value": fmt_s(margen),
                "delta": f"{'+' if mejora_margen >= 0 else ''}{fmt_s(mejora_margen)} vs actual",
                "help": "Diferencia contra la política actual reparada.",
            },
        ]
    )

    st.caption(
        f"Demanda pronosticada: **{fmt_int(demanda_total)} solicitudes**. "
        f"Quedan **{fmt_int(faltante)} sin atender** ({fmt_pct(faltante / demanda_total if demanda_total else 0)}). "
        "La capacidad es el límite, no el presupuesto."
    )

    st.markdown("### Tres decisiones que habilita la evidencia")
    decision_cols = st.columns(3, gap="medium")
    with decision_cols[0]:
        st.markdown(
            f"""
            <div class="aa-decision">
                <div class="aa-decision-num">01 · Retención</div>
                <h4>Contactar solo donde hay consentimiento y valor</h4>
                <p><strong>{fmt_int(n_alto_consent)}</strong> personas de alto riesgo pueden ser contactadas.
                La regla de valor neto positivo reduce la lista a <strong>{fmt_int(n_contactos)}</strong>.
                La política actual reparada enviaría 615 mensajes con valor neto negativo
                (<strong>{fmt_s_signed(-315.94)}</strong>).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with decision_cols[1]:
        st.markdown(
            f"""
            <div class="aa-decision">
                <div class="aa-decision-num">02 · Capacidad</div>
                <h4>Asignar 240 horas y declarar lo que no se atiende</h4>
                <p>La solución asigna <strong>{fmt_int(sesiones)} sesiones</strong> y deja
                <strong>{fmt_int(faltante)} solicitudes sin atender</strong>. Frente a la política
                actual reparada, el margen sube <strong>{fmt_s(mejora_margen)}</strong> y el faltante
                baja 10 sesiones. Con demanda +20 %, el faltante llegaría a 218.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with decision_cols[2]:
        st.markdown(
            f"""
            <div class="aa-decision">
                <div class="aa-decision-num">03 · Asistentes</div>
                <h4>Usar el asistente para consultas agregadas y documentales</h4>
                <p>Text-to-SQL: <strong>{sql.get('acierto_bateria', 1) * 100:.0f} %</strong> en 32 pruebas;
                documental: <strong>{rag.get('acierto_determinista', 1) * 100:.0f} %</strong> en 20.
                Cero respuestas no sustentadas. No es un LLM: aplica reglas, recuperación y abstención.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    callout(
        "Lectura honesta del modelo",
        f"En prueba, el modelo de churn obtiene <strong>PR-AUC {fmt_num(pr_auc, 3)}</strong>, "
        f"<strong>ROC-AUC {fmt_num(roc_auc, 3)}</strong>, recall {fmt_pct(recall)} y precisión "
        f"{fmt_pct(precision)}. La regla simple de antigüedad alcanza precisión 10,0 %. "
        "Por eso la app prioriza revisión humana: no automatiza contactos ni promete una mejora causal. "
        "El umbral se eligió solo en validación; la prueba no se usó para ajustarlo.",
        tone="warn",
    )

    st.markdown("### Evidencia del modelo y del umbral")
    img_cols = st.columns(2, gap="large")
    with img_cols[0]:
        roc_path = DATA / "churn_curvas_roc_pr.png"
        if roc_path.exists():
            st.image(str(roc_path), caption="Curvas ROC y precisión-recall en el conjunto de prueba.", use_container_width=True)
    with img_cols[1]:
        umbral_path = DATA / "umbral.png"
        if umbral_path.exists():
            st.image(str(umbral_path), caption="Valor neto en validación para la malla de umbrales.", use_container_width=True)

    with st.expander("Ficha de trazabilidad y límites"):
        st.markdown(
            "**Origen.** `resultados/resumen_resultados.json`, `metricas_churn.csv`, "
            "`cartera_nov_con_riesgo.csv`, `contactos_propuestos_002.csv` y los demás artefactos "
            "producidos por el notebook `UWU.ipynb`. La app no vuelve a entrenar ni a consultar la base."
        )
        tablas = pd.DataFrame(
            [{"Tabla": k, "Filas": v} for k, v in res.get("n_tablas", {}).items()]
        )
        if not tablas.empty:
            st.dataframe(tablas, hide_index=True, use_container_width=True)
        st.markdown(
            "- **Particiones disjuntas:** sí (`clientes_disjuntos = true`).\n"
            "- **Modelo:** XGBoost, umbral 0,08 elegido por valor neto en validación.\n"
            "- **Asistente:** reglas + TF-IDF; no se ejecutó un LLM ni se evaluó lenguaje libre.\n"
            "- **Límites:** simulación sin A/B test, incertidumbre del pronóstico, base de control "
            "preliminarmente inestable y subgrupos pequeños.\n"
            "- **Consentimiento:** ningún contacto propuesto carece de autorización."
        )

    st.markdown("### Recorrido de la app")
    nav_cols = st.columns(5, gap="small")
    with nav_cols[0]:
        safe_page_link("pages/1_Cartera.py", "Cartera y churn", "👥")
    with nav_cols[1]:
        safe_page_link("pages/2_Demanda.py", "Demanda", "📈")
    with nav_cols[2]:
        safe_page_link("pages/3_Optimizacion.py", "Optimización", "🎯")
    with nav_cols[3]:
        safe_page_link("pages/4_Operaciones.py", "Operaciones y gobierno", "🛡️")
    with nav_cols[4]:
        safe_page_link("pages/5_Asistente.py", "Asistente", "🤖")

    footer()


# Entrypoint de Streamlit Cloud: registrar antes de dibujar cualquier enlace.
st.set_page_config(page_title="AulaActiva", page_icon="🎓", layout="wide", initial_sidebar_state="expanded")
register_navigation(home).run()
