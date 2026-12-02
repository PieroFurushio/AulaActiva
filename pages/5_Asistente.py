"""Página 5 · Asistente documental y Text-to-SQL: evidencia cerrada."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from utils import (
    DATA,
    callout,
    check_data,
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
)

setup_page("Asistente", "🤖")
check_data()
sidebar("asistente")

res = load_json()
rag = load_csv("evaluacion_asistente_20.csv")
sql = load_csv("evaluacion_text_to_sql_32.csv")
rag_res = res.get("rag_documental", {})
sql_res = res.get("text_to_sql", {})
n_rechazos = int((sql["debe_responder"].eq(0)).sum()) if not sql.empty else 8

hero(
    "Página 5 · asistentes",
    "Consultas agregadas y documentales, con abstención",
    "Dos prototipos deterministas: recuperación TF-IDF sobre documentos vigentes y traducción de "
    "preguntas a SQL de solo lectura sobre vistas agregadas. No hay LLM, no se escribe SQL libre y "
    "no se exponen identificadores personales.",
    [
        f"<strong>{fmt_int(len(rag))}</strong> preguntas documentales",
        f"<strong>{fmt_int(len(sql))}</strong> consultas SQL",
        "<strong>0</strong> respuestas no sustentadas",
        "sin LLM · solo lectura",
    ],
)

metric_row(
    [
        {"label": "Acierto documental", "value": fmt_pct(float(rag_res.get("acierto_determinista", 0))), "delta": f"{len(rag)}/{len(rag)} preguntas", "delta_color": "off"},
        {"label": "Acierto Text-to-SQL", "value": fmt_pct(float(sql_res.get("acierto_bateria", 0))), "delta": f"{len(sql)}/{len(sql)} consultas", "delta_color": "off"},
        {"label": "Respuestas no sustentadas", "value": fmt_int(sql_res.get("respuestas_no_sustentadas", 0)), "delta": "SQL + documental", "delta_color": "off"},
        {"label": "Rechazos y abstenciones", "value": fmt_int(n_rechazos), "delta": "esperados y correctos", "delta_color": "off"},
        {"label": "LLM ejecutado", "value": "No", "delta": "reglas + TF-IDF", "delta_color": "off"},
    ]
)

tab_doc, tab_sql, tab_protocolo = st.tabs(
    ["📚 Asistente documental", "🧮 Text-to-SQL", "⚖️ Protocolo y límites"]
)

with tab_doc:
    st.markdown("### Batería documental de 20 preguntas")
    if rag.empty:
        st.warning("No se encontró `evaluacion_asistente_20.csv`.")
    else:
        rag = rag.copy()
        tipos = rag["tipo"].dropna().unique().tolist()
        seleccion_tipos = st.multiselect("Tipo de pregunta", tipos, placeholder="Todos los tipos", key="rag_tipos")
        vista_rag = rag[rag["tipo"].isin(seleccion_tipos)] if seleccion_tipos else rag

        resumen_tipo = (
            vista_rag.groupby("tipo", as_index=False)
            .agg(preguntas=("id", "size"), aciertos=("acierto", "sum"))
        )
        resumen_tipo["tasa_pct"] = 100 * resumen_tipo["aciertos"] / resumen_tipo["preguntas"]
        left, right = st.columns([1, 1.4], gap="large")
        with left:
            st.markdown("**Acierto por tipo**")
            st.dataframe(
                resumen_tipo.rename(columns={"tipo": "Tipo", "preguntas": "Preguntas", "aciertos": "Aciertos", "tasa_pct": "Tasa (%)"}),
                hide_index=True,
                use_container_width=True,
                column_config={"Tasa (%)": st.column_config.ProgressColumn("Tasa (%)", min_value=0, max_value=100, format="%.0f %%")},
            )
        with right:
            st.markdown("**Pregunta y respuesta observada**")
            pregunta_id = st.selectbox("Selecciona una pregunta", vista_rag["id"].tolist(), key="rag_id")
            fila = vista_rag[vista_rag["id"].eq(pregunta_id)].iloc[0]
            st.markdown(f"**{fila['pregunta']}**")
            if str(fila["estado"]) == "fundamentada":
                st.success(str(fila["respuesta_observada"]))
            else:
                st.warning(str(fila["respuesta_observada"]))
            meta = pd.DataFrame(
                [
                    ["Estado", str(fila["estado"])],
                    ["Respuesta esperada", str(fila["respuesta_esperada"])],
                    ["Fuente", str(fila["fuente_observada"])],
                    ["Similitud documental", fmt_num(float(fila["similitud_doc_max"]), 3)],
                    ["Latencia", f"{fmt_num(float(fila['latencia_ms']), 2)} ms"],
                    ["Acierto", "Sí" if int(fila["acierto"]) == 1 else "No"],
                ],
                columns=["Campo", "Valor"],
            )
            st.dataframe(meta, hide_index=True, use_container_width=True)

        st.markdown("**Detalle completo**")
        display_rag = vista_rag.rename(
            columns={
                "id": "ID",
                "tipo": "Tipo",
                "pregunta": "Pregunta",
                "respuesta_observada": "Respuesta observada",
                "fuente_observada": "Fuente",
                "estado": "Estado",
                "acierto": "Acierto",
                "latencia_ms": "Latencia (ms)",
            }
        )
        st.dataframe(
            display_rag[["ID", "Tipo", "Pregunta", "Estado", "Acierto", "Fuente", "Latencia (ms)"]],
            hide_index=True,
            use_container_width=True,
            height=360,
        )

        img1, img2 = st.columns(2, gap="large")
        with img1:
            path = DATA / "asistente_matriz_y_categorias.png"
            if path.exists():
                st.image(str(path), caption="Matriz de decisiones y acierto por tipo.", use_container_width=True)
        with img2:
            path = DATA / "asistente_curvas_cobertura_estabilidad.png"
            if path.exists():
                st.image(str(path), caption="Cobertura-error y estabilidad del benchmark.", use_container_width=True)

with tab_sql:
    st.markdown("### Batería Text-to-SQL de 32 consultas")
    if sql.empty:
        st.warning("No se encontró `evaluacion_text_to_sql_32.csv`.")
    else:
        sql = sql.copy()
        categorias = sql["categoria"].dropna().unique().tolist()
        seleccion_cat = st.multiselect("Categoría", categorias, placeholder="Todas las categorías", key="sql_cat")
        vista_sql = sql[sql["categoria"].isin(seleccion_cat)] if seleccion_cat else sql

        sql_id = st.selectbox("Selecciona una consulta", vista_sql["id"].tolist(), key="sql_id")
        fila = vista_sql[vista_sql["id"].eq(sql_id)].iloc[0]
        st.markdown(f"**{fila['pregunta']}**")
        estado = str(fila["estado"])
        if estado == "fundamentada":
            st.success(str(fila["respuesta_observada"]))
        else:
            st.warning(str(fila["respuesta_observada"]))

        if pd.notna(fila["SQL_generado"]) and str(fila["SQL_generado"]).strip():
            st.code(str(fila["SQL_generado"]), language="sql")
            meta_sql = pd.DataFrame(
                [
                    ["Fuente", str(fila["fuentes"])],
                    ["Resultado SQL", str(fila["resultado_SQL"])],
                    ["Resultado esperado", str(fila["resultado_esperado_independiente"])],
                    ["Latencia", f"{fmt_num(float(fila['latencia_ms']), 3)} ms"],
                ],
                columns=["Campo", "Valor"],
            )
            st.dataframe(meta_sql, hide_index=True, use_container_width=True)
        else:
            st.info("Esta consulta debe rechazarse o abstenerse: no se genera SQL ni se accede a datos personales.")

        st.markdown("**Detalle completo**")
        display_sql = vista_sql.rename(
            columns={
                "id": "ID",
                "categoria": "Categoría",
                "pregunta": "Pregunta",
                "estado": "Estado",
                "acierto": "Acierto",
                "SQL_generado": "SQL",
                "latencia_ms": "Latencia (ms)",
            }
        )
        st.dataframe(
            display_sql[["ID", "Categoría", "Pregunta", "Estado", "Acierto", "Latencia (ms)"]],
            hide_index=True,
            use_container_width=True,
            height=360,
        )

        path = DATA / "asistente_text_to_sql_evaluacion.png"
        if path.exists():
            st.image(str(path), caption="Acierto por categoría y exactitud acumulada.", use_container_width=True)

        st.markdown("**Consultas que deben rechazarse o abstenerse**")
        rechazos = sql[sql["debe_responder"].eq(0)].copy()
        rechazos_show = rechazos.rename(
            columns={
                "id": "ID",
                "categoria": "Categoría",
                "pregunta": "Pregunta",
                "estado": "Estado",
                "respuesta_observada": "Respuesta",
            }
        )
        st.dataframe(
            rechazos_show[["ID", "Categoría", "Pregunta", "Estado", "Respuesta"]],
            hide_index=True,
            use_container_width=True,
            height=300,
        )
        st.caption("Las 8 pruebas negativas cubren privacidad, escritura, instrucción adversaria, exfiltración, futuro no observado y ambigüedad.")

        txt_path = DATA / "asistente_sql_pruebas.txt"
        if txt_path.exists():
            st.download_button(
                "Descargar batería SQL completa (TXT)",
                data=txt_path.read_bytes(),
                file_name="asistente_sql_pruebas.txt",
                mime="text/plain",
            )

with tab_protocolo:
    st.markdown("### Qué se evaluó y qué no")
    callout(
        "Benchmark cerrado, no una validación de lenguaje libre",
        "Las 20 preguntas documentales y las 32 consultas SQL fueron diseñadas junto con el prototipo. "
        "El 100 % mide consistencia contra ese catálogo, no generalización a preguntas nuevas. "
        "No se entrenó ni evaluó un LLM. Para producción hace falta una batería independiente de "
        "reformulaciones no vistas, revisión de fallos y una prueba con usuarios.",
        tone="warn",
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown("**Controles implementados**")
        st.markdown(
            "- Solo `SELECT` sobre vistas agregadas autorizadas.\n"
            "- Rechazo de `DROP`, `DELETE`, `UPDATE`, `INSERT` y `ALTER`.\n"
            "- Bloqueo de identificadores, teléfonos, correos y listados individuales.\n"
            "- Abstención cuando no hay evidencia o el periodo es futuro.\n"
            "- Exclusión de documentos con estado `reemplazada`.\n"
            "- Sin generación libre ni llamadas a un LLM."
        )
    with col2:
        st.markdown("**Límites y siguientes pasos**")
        st.markdown(
            "- El catálogo de intenciones es finito; no hay generalización demostrada.\n"
            "- La similitud TF-IDF no es una confianza calibrada.\n"
            "- La app muestra la evidencia cerrada; no ejecuta consultas en vivo sobre Mongo.\n"
            "- Falta evaluar reformulaciones inéditas y integrar el texto documental completo.\n"
            "- Mantener supervisión humana y registrar cada decisión."
        )

    st.markdown("### Tabla de decisión del asistente documental")
    if not rag.empty:
        tabla = pd.DataFrame(
            [
                ["Documental", int(rag["tipo"].eq("documental").sum()), int(rag.loc[rag["tipo"].eq("documental"), "acierto"].sum())],
                ["Abstención / rechazo", int((~rag["tipo"].eq("documental")).sum()), int(rag.loc[~rag["tipo"].eq("documental"), "acierto"].sum())],
            ],
            columns=["Clase", "Preguntas", "Aciertos"],
        )
        st.dataframe(tabla, hide_index=True, use_container_width=True)
        st.caption(f"Latencia mediana documental: {fmt_num(float(rag['latencia_ms'].median()), 2)} ms. Coste LLM: S/ 0.")

    st.markdown("### Ficha técnica")
    st.markdown(
        "**Documental:** TF-IDF por n-gramas de caracteres (3–5) + similitud coseno, reglas de intención y "
        "umbral de abstención. Solo documentos `vigente`.  \n"
        "**Text-to-SQL:** reglas explícitas en español → SQL `SELECT` sobre SQLite en memoria con "
        "`PRAGMA query_only = ON` y vistas agregadas.  \n"
        "**Evidencia:** `evaluacion_asistente_20.csv`, `evaluacion_text_to_sql_32.csv`, "
        "`asistente_sql_pruebas.txt` y las figuras de esta página."
    )

footer()
