# AulaActiva · Bloque 7 (Streamlit)

App de visualización de la evidencia analítica del caso AulaActiva. **No reentrena modelos ni consulta MongoDB en vivo**: lee `resultados/*.csv`, `*.json` y `*.png` producidos por el notebook `UWU.ipynb`.

## Ejecutar en local

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Abre `http://localhost:8501`.

## Estructura

```text
AulaActiva_bloque7/
├─ app.py                     # Resumen ejecutivo
├─ utils.py                   # Carga, formato, tema y componentes
├─ pages/
│  ├─ 1_Cartera.py            # Cartera, riesgo, consentimiento y contactos
│  ├─ 2_Demanda.py            # Pronóstico y validación naive vs estadístico
│  ├─ 3_Optimizacion.py       # MILP, escenario +20 % y comparación de políticas
│  ├─ 4_Operaciones.py        # Control, anomalías, subgrupos, SHAP y gobierno
│  └─ 5_Asistente.py          # 20 preguntas documentales y 32 Text-to-SQL
├─ resultados/                # Evidencia generada por el notebook
├─ .streamlit/config.toml
├─ requirements.txt
├─ informe_gerencial.md/.docx    # Informe de 2 páginas para gerencia
├─ diapositivas.md/.pptx         # 7 diapositivas con notas del expositor
├─ build_informe.py              # Regenera el DOCX desde el Markdown
└─ build_diapositivas.py         # Regenera el PPTX desde el guion
```

## Fuente de datos

La app solo usa estos artefactos:

- `resumen_resultados.json`: KPIs, métricas, optimización, pronóstico y asistentes.
- `cartera_nov_con_riesgo.csv`: 1 185 elegibles con score y consentimiento.
- `contactos_propuestos_002.csv`: 177 contactos con valor neto positivo.
- `metricas_churn.csv`, `pronostico_*.csv`, `comparacion_politicas.csv`.
- `carta_control_*.csv`, `auditoria_subgrupos.csv`, `shap_variables.csv`.
- `evaluacion_asistente_20*.csv`, `evaluacion_text_to_sql_32.csv`.
- `*.png`: ROC/PR, umbral, SHAP, control y figuras del asistente.

Si el notebook cambia, vuelve a ejecutarlo completo y reemplaza `resultados/`. La app refresca con el botón **Actualizar datos** del menú lateral.

## Streamlit Community Cloud

1. Sube esta carpeta a un repositorio de GitHub.
2. En Streamlit Community Cloud elige el repo y la rama.
3. **Main file path:** `app.py`.
4. No necesitas secrets: la app no consulta Mongo. Si en el futuro se añade una consulta en vivo, configura `MONGO_URI` en Secrets y usa `st.secrets`.
5. Verifica que `resultados/` esté versionado. Sin esa carpeta la app muestra un error accionable y se detiene.

## Cifras que muestra la app

| Indicador | Valor | Fuente |
|---|---:|---|
| Elegibles noviembre | 1 185 | `cartera_nov_con_riesgo.csv` |
| Con consentimiento | 1 057 (89,2 %) | ídem |
| Alto riesgo (p ≥ 0,08) | 460 (38,8 %) | ídem |
| Contactables de alto riesgo | 414 | ídem |
| Contactos propuestos | 177 | `contactos_propuestos_002.csv` |
| Valor neto esperado (efecto 2 %) | S/ 125 | `resumen_resultados.json` |
| Tutorías asignadas | 480 sesiones / 240 h | ídem |
| Margen de tutorías | S/ 9 860 | ídem |
| Demanda no atendida | 101 | ídem |
| Text-to-SQL | 32/32 | `evaluacion_text_to_sql_32.csv` |
| Documental | 20/20 | `evaluacion_asistente_20.csv` |

## Límites que la app declara

- El modelo de churn tiene desempeño limitado fuera de muestra: PR-AUC 0,143 y ROC-AUC 0,628 en prueba. Se usa para priorizar, no para automatizar.
- La simulación económica no es un A/B test ni demuestra causalidad.
- La base de las cartas de control tiene alertas internas (1/1/2); los límites son preliminares.
- Los subgrupos pequeños no permiten conclusiones de equidad.
- Los asistentes son deterministas y se evaluaron con baterías cerradas; no son un LLM en producción.
- `controles_recepcion.csv` está vacío en esta corrida; la app no inventa esos controles.

## Informe y diapositivas

- `informe_gerencial.md` / `informe_gerencial.docx`: 2 páginas para gerencia.
- `diapositivas.md` / `diapositivas.pptx`: 7 diapositivas con storytelling y notas del expositor.

## Identidad visual

La app abre en **modo oscuro corporativo** por defecto: fondo azul noche con degradado y halos suaves, tarjetas en azul pizarra, acento azul eléctrico, barra lateral en azul marino con brillo cian y navegación activa resaltada. Las métricas, tablas, pestañas, expanders, bloques de código y figuras se adaptan al fondo oscuro para evitar superficies blancas que deslumbren. Las imágenes PNG exportadas por el notebook reciben un tratamiento visual de inversión para integrarse sin alterar los datos. El sistema de color está centralizado en `utils.py` y `.streamlit/config.toml`.

## Verificación realizada

- `python -m py_compile` sobre `app.py`, `utils.py` y las cinco páginas: correcto.
- `AppTest` de Streamlit con las cinco páginas, filtros de cartera, líneas de control, dimensiones de subgrupos y preguntas del asistente: sin excepciones.
- `streamlit run app.py --server.headless true`: respuesta HTTP 200.
- Revisión en navegador de las seis pantallas: fondo `#07111F` con degradado, tarjetas `#0F1E35`, sidebar azul marino con degradado y sin superficies blancas de más de 300 px².
- Navegación lateral propia (`SIDEBAR_ITEMS` en `utils.py`): seis enlaces con icono, resaltado de la página activa y URLs internas (`/`, `/Cartera`, `/Demanda`, `/Optimizacion`, `/Operaciones`, `/Asistente`). Verificada en las seis pantallas.
- Enlaces de “Recorrido de la app”: se probó el fallback simulando un fallo de `st.page_link`; renderiza los 5 enlaces internos sin excepción.
- Informe DOCX: 2 páginas y 4 tablas (conteo de Word).
- PPTX: 7 diapositivas y notas del expositor en las siete.

## Si Streamlit Cloud no reconoce una página

La barra lateral usa navegación HTML propia (`sidebar()` + `SIDEBAR_ITEMS`), con enlaces internos directos (`/Cartera`, `/Demanda`, etc.), por lo que no depende del registro automático de páginas de Streamlit. La navegación nativa duplicada se oculta con CSS. Si un enlace lateral devuelve “Page not found”, verifica que la carpeta `pages/` esté subida al repositorio con sus cinco archivos.

El bloque “Recorrido de la app” usa `safe_page_link()`: intenta `st.page_link` y, si el despliegue no registra la ruta, cae a un enlace HTML interno (`/Cartera`, `/Demanda`, etc.). Esto evita que un fallo de registro tumbe la página de inicio.

## Nota sobre este entorno

La carpeta original del workspace (`...\OneDrive\Documentos\Proyecto predeterminado`) tiene una regla heredada `Everyone:(DENY)(DC)` que impide crear archivos. Por eso el entregable se generó en `...\Downloads\AulaActiva_bloque7`. Copia o descomprime esta carpeta en tu workspace habitual y ejecuta `streamlit run app.py`.
