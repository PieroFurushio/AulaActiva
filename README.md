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

## Corrección de navegación

Las seis opciones usan `st.page_link()` con rutas de archivos registradas por Streamlit. No se usan enlaces HTML absolutos ni fallbacks a URLs que podrían no existir. El menú nativo duplicado se desactiva mediante `[client] showSidebarNavigation = false` en `.streamlit/config.toml`; se conserva el menú personalizado y el tema oscuro.

La barra lateral se dibuja antes de verificar la evidencia, de modo que se puede navegar incluso si falta `resultados/`. La carpeta `pages/` debe estar al mismo nivel que `app.py`.

## Instalación de esta corrección

1. Extrae el ZIP y copia su contenido a la carpeta original de tu proyecto, reemplazando los archivos coincidentes. Conserva tu carpeta `resultados/` completa (no viene en el ZIP), el notebook y otros entregables.
2. Comprueba que `pages/` contenga las cinco páginas y `.streamlit/` contenga `config.toml`. Incluye ambas carpetas en GitHub si usas Streamlit Cloud.
3. Desde la carpeta que contiene `app.py`, ejecuta `pip install -r requirements.txt` si es necesario y luego `streamlit run app.py`.
4. Comprueba que los seis enlaces del menú cambien de página y que puedas regresar al resumen ejecutivo. El botón Actualizar datos conserva su comportamiento.

Validación de esta entrega: compilación de los siete archivos Python, rutas de navegación existentes y configuración TOML válida. No se incluyó la carpeta de evidencia y no se ejecutaron pruebas de navegador en este entorno.
