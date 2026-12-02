# AulaActiva · Informe gerencial

**Retención, capacidad y asistentes: qué decidir con la evidencia disponible**  
Corte de cartera: 01 de noviembre de 2026 · Semana 14 · Ciclo 2026-II  
Preparado para: Gerencia de AulaActiva · Elaborado por: Equipo de Analítica

---

## 1. Resumen para decidir

La evidencia permite tres decisiones, con una condición común: **mantener supervisión humana y no automatizar contactos ni sanciones**. La app del Bloque 7 es una capa de lectura sobre 32 artefactos analíticos; no reentrena modelos ni consulta la base en vivo.

1. **Retención:** hay **1 185** suscriptores elegibles y **1 057** con consentimiento (89,2 %). **460** superan el umbral de riesgo 0,08 y **414** son contactables. La regla de valor neto positivo reduce la lista a **177** personas. Con un efecto incremental supuesto del 2 %, el valor neto esperado es **S/ 125**, frente a **−S/ 316** de la política actual reparada: una diferencia de **S/ 441** bajo el mismo supuesto.
2. **Capacidad:** la optimización asigna **480 sesiones / 240 horas** con costo **S/ 11 740** (presupuesto S/ 12 000) y margen **S/ 9 860**. Deja **101 solicitudes sin atender** (17,4 % de 581). Frente a la política actual reparada, el margen sube **S/ 702** y el faltante baja 10 sesiones. Con demanda +20 %, el faltante sube a **218**: la capacidad es el límite.
3. **Asistentes:** el prototipo Text-to-SQL acierta **32/32** consultas cerradas y el documental **20/20**, con **0 respuestas no sustentadas** y **0 LLM ejecutados**. Es un resultado de consistencia contra un catálogo diseñado con el prototipo, no una prueba de generalización.

**Advertencia central:** el modelo de churn tiene desempeño limitado fuera de muestra. En prueba: **PR-AUC 0,143**, **ROC-AUC 0,628**, recall 51,9 % y precisión 14,0 %. La regla simple de antigüedad alcanza precisión 10,0 %. El modelo sirve para **priorizar revisión**, no para decidir por sí solo. Las cifras económicas son simulaciones sin A/B test y no demuestran causalidad.

---

## 2. Decisión 1 · Retención: contactar solo donde hay consentimiento y valor

| Indicador | Política actual reparada | Optimización propuesta |
|---|---:|---:|
| Mensajes (personas) | 615 | 177 |
| Contactos sin consentimiento | 0 | 0 |
| Costo de contactos (S/) | 615 | 177 |
| Valor neto esperado, efecto 2 % (S/) | −315,94 | 125,09 |
| Sesiones de tutoría atendidas | 470 | 480 |
| Horas de tutoría | 235 | 240 |
| Costo de tutorías (S/) | 11 992 | 11 740 |
| Margen de tutorías (S/) | 9 158 | 9 860 |
| Demanda no atendida (sesiones) | 111 | 101 |

**Recomendación.** Ejecutar un piloto con las 177 personas que tienen consentimiento y valor neto positivo, con guion aprobado y registro de resultados. No usar la regla de antigüedad ni ampliar la lista sin volver a estimar el valor neto. La política actual reparada envía 615 mensajes y destruye valor bajo el mismo supuesto: cada contacto cuesta S/ 1 y el retorno esperado no lo compensa.

**Condiciones.** El efecto del 2 % es un supuesto, no una medición. Sin experimento controlado no se puede afirmar que el contacto retenga. El umbral 0,08 se eligió solo en validación; la prueba no se usó para ajustarlo. El modelo tiene overfitting visible (entrenamiento PR-AUC 0,603; prueba 0,143), por lo que se requiere monitoreo y recalibración.

---

## 3. Decisión 2 · Capacidad: 240 horas no alcanzan para toda la demanda

| Línea | Demanda | Asignado | Cobertura | Faltante |
|---|---:|---:|---:|---:|
| Datos y Analítica | 221 | 140 | 63,3 % | 81 |
| Gestión y Liderazgo | 200 | 180 | 90,0 % | 20 |
| Idiomas y Comunicación | 160 | 160 | 100,0 % | 0 |
| **Total** | **581** | **480** | **82,6 %** | **101** |

**Recomendación.** Aprobar el plan de 480 sesiones y comunicar explícitamente las 101 solicitudes no atendidas. La reasignación frente a la política actual reparada es: Datos y Analítica **−66**, Gestión y Liderazgo **+22**, Idiomas y Comunicación **+54**. El margen mejora **S/ 702** y el faltante baja de 111 a 101 sin añadir presupuesto ni horas.

**Escenario de estrés.** Con demanda +20 % (698 solicitudes), el plan mantiene 480 sesiones y el faltante sube a **218**. La restricción activa es la capacidad, no el presupuesto: el costo queda en S/ 11 740, por debajo de S/ 12 000. Si gerencia prioriza cobertura, debe ampliar horas o precio; el modelo no puede crear capacidad.

**Condiciones.** El óptimo es determinista y no incorpora incertidumbre, horarios, disponibilidad docente ni costos fijos. El estado del solver es **ÓPTIMO** y la solución es factible, pero sigue siendo un plan bajo supuestos.

---

## 4. Decisión 3 · Asistentes: usar para consultas agregadas y documentales, no para lenguaje libre

- **Text-to-SQL:** 32/32 consultas cerradas, 24 analíticas y 8 rechazos/abstenciones esperadas; 0 respuestas no sustentadas; solo `SELECT` sobre vistas agregadas; sin identificadores personales.
- **Documental:** 20/20 preguntas cerradas, 12 documentales y 8 de abstención/rechazo; 0 respuestas no sustentadas; solo documentos `vigente`; TF-IDF + reglas, sin LLM.
- **Límite:** ambas baterías se diseñaron junto con el prototipo. El 100 % mide consistencia contra el catálogo, no generalización. Antes de producción se necesitan reformulaciones inéditas, revisión de fallos y prueba con usuarios.
- **Uso propuesto:** consultas internas agregadas y consulta de políticas vigentes, con abstención obligatoria y revisión humana. No emitir promesas de empleo, títulos ni resultados.

---

## 5. Riesgos y controles

| Riesgo | Evidencia | Control propuesto |
|---|---|---|
| Modelo con desempeño limitado fuera de muestra | PR-AUC 0,143; ROC-AUC 0,628 en prueba | Priorización con revisión humana; recalibrar y monitorear; no automatizar |
| Base de control inestable | 1/1/2 alertas en el periodo base | Suspender alarmas automáticas; reconstruir base validada antes de producción |
| Duplicados y registros imposibles | 280 duplicados exactos; 25 estudios > 24 h; 42 respuestas > 120 min | Cuarentena, trazabilidad y corrección con bitácora; no borrar sin evidencia |
| Subgrupos pequeños | n < 30 o pocos positivos en varios grupos | Reportar denominadores; no afirmar equidad ni sesgo con esta muestra |
| Simulación sin causalidad | Efecto del 2 % supuesto; sin A/B test | Piloto controlado y medición de efecto antes de escalar |
| Privacidad y consentimiento | 128 elegibles sin consentimiento | Exclusión obligatoria; extractos seudonimizados; revisión legal |
| Asistente con catálogo finito | 32 y 20 preguntas cerradas; sin LLM | Abstención por defecto; ampliar batería independiente; supervisión humana |

También queda pendiente formalizar el plazo de retención y completar `controles_recepcion.csv`, que está vacío en esta corrida. No se deben inventar esos controles.

---

## 6. Próximos pasos

| Horizonte | Acción | Responsable propuesto | Evidencia de cierre |
|---|---|---|---|
| 0–30 días | Aprobar piloto de retención con 177 contactos y grupo de comparación | Gerencia Comercial + Analítica | Protocolo y resultados del piloto |
| 0–30 días | Congelar plan de 480 sesiones y comunicar faltante de 101 | Coordinación Académica | Plan publicado y liste de espera |
| 30–60 días | Reconstruir base de control y revalidar límites | Calidad + Operaciones | Carta estable y registro de causa raíz |
| 30–60 días | Probar el asistente con preguntas no vistas y revisar fallos | Integración + Analítica | Batería independiente y defectos |
| 60–90 días | Formalizar retención, accesos y supervisión humana | Gobierno + Legal | Acta de conformidad |
| 60–90 días | Desplegar la app con URL probada y conciliación de KPIs | Integración | URL, bitácora y comparación con el JSON |

**Conclusión.** La evidencia es suficiente para **priorizar y planificar**, no para prometer resultados ni operar sin supervisión. La decisión más sólida es la de capacidad: el plan es factible y mejora el margen sin exceder el presupuesto. La de retención debe probarse con un piloto. La de asistentes debe quedarse en consultas agregadas y documentales mientras no exista una evaluación independiente.
