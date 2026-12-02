# AulaActiva · Bloque 7
## De la evidencia a una decisión supervisada

**7 diapositivas para gerencia · Ciclo 2026-II · Semana 14**

---

## Diapositiva 1 · Portada

**Kicker:** BLOQUE 7 · DESPLIEGUE ANALÍTICO · SEMANA 14

**Título:** De la evidencia a una decisión supervisada

**Subtítulo:** Retención, capacidad y asistentes con límites explícitos.

**Cifras de entrada:** 1 185 elegibles · 1 057 con consentimiento · 480 tutorías · 0 LLM en producción

**Pie:** La app no reentrena ni contacta personas: convierte 32 artefactos en una decisión revisable.

**Notas del expositor:**
Abrir con la idea central: no venimos a presentar un modelo perfecto, sino una forma de decidir con evidencia y con límites. La app del Bloque 7 es una capa de lectura sobre los resultados del notebook. No consulta Mongo, no reentrena y no envía mensajes. Al final de la presentación, gerencia debe tomar tres decisiones: aprobar el plan de capacidad, autorizar un piloto de retención y mantener el asistente en consultas agregadas con supervisión.

---

## Diapositiva 2 · El marco

**Kicker:** 01 · EL MARCO

**Título:** El problema no es falta de datos. Es decidir con límites.

**Embudo:**
1 185 elegibles → 1 057 con consentimiento → 460 alto riesgo → 414 contactables → 177 contactos propuestos.

**Lectura:** La lista se reduce por diseño: consentimiento, riesgo y valor neto. No por falta de datos.

**Tres decisiones:**
- Retención: a quién contactar y con qué valor esperado.
- Capacidad: cuánto cabe en 240 horas y qué queda fuera.
- Asistentes: qué preguntar y cuándo deben callar.

**Advertencia:** En prueba, el modelo de churn tiene PR-AUC 0,143 y ROC-AUC 0,628. Prioriza revisión; no decide solo.

**Notas del expositor:**
Explicar el embudo: de 1 185 elegibles, 1 057 dieron consentimiento; 460 superan el umbral 0,08; 414 son contactables; y la regla de valor neto positivo reduce la lista a 177. Cada filtro tiene una razón: privacidad, riesgo y economía. La advertencia es deliberada: el modelo tiene desempeño limitado fuera de muestra. No se debe usar para automatizar contactos. La pregunta de la presentación no es “¿el modelo es bueno?”, sino “¿qué decisión permite tomar con supervisión?”.

---

## Diapositiva 3 · Retención

**Kicker:** 02 · RETENCIÓN

**Título:** Menos mensajes, más valor (bajo un supuesto)

**Comparación:**
- Política actual reparada: 615 mensajes · valor neto −S/ 316.
- Propuesta: 177 mensajes · valor neto +S/ 125.
- Diferencia: +S/ 441 con el mismo supuesto de efecto del 2 %.

**Condiciones:**
- 0 contactos sin consentimiento.
- Umbral 0,08 elegido solo en validación.
- 414 personas contactables de alto riesgo; 177 con valor neto positivo.
- El efecto del 2 % es un supuesto de simulación, no una mejora causal demostrada.

**Recomendación:** Piloto con las 177 personas y grupo de comparación, antes de escalar.

**Notas del expositor:**
La política actual reparada envía 615 mensajes y, con el mismo supuesto del 2 %, destruye valor: −S/ 316. La propuesta reduce a 177 personas con consentimiento y valor neto positivo, y obtiene +S/ 125. La diferencia es S/ 441, pero no es una ganancia demostrada: es una simulación. Insistir en que el umbral se eligió en validación y que la prueba no se usó para ajustarlo. La decisión responsable es un piloto con grupo de comparación; no un envío masivo.

---

## Diapositiva 4 · Capacidad

**Kicker:** 03 · CAPACIDAD

**Título:** 240 horas no alcanzan para toda la demanda

**Demanda vs asignación:**
- Datos y Analítica: 221 solicitadas · 140 asignadas · 81 sin atender.
- Gestión y Liderazgo: 200 · 180 · 20.
- Idiomas y Comunicación: 160 · 160 · 0.
- Total: 581 solicitadas · 480 asignadas · 101 sin atender (17,4 %).

**Comparación de políticas:**
- Actual reparada: margen S/ 9 158 · faltante 111.
- Optimización: margen S/ 9 860 · faltante 101.
- Reasignación: Datos −66 · Gestión +22 · Idiomas +54.

**Estrés:** Con demanda +20 % (698 solicitudes), el faltante sube a 218. La restricción es capacidad, no presupuesto: costo S/ 11 740 < S/ 12 000.

**Notas del expositor:**
La decisión más sólida es la de capacidad: el plan es factible, usa 240 horas completas, cuesta S/ 11 740 y deja margen de S/ 9 860. Frente a la política actual reparada, mejora el margen en S/ 702 y reduce el faltante de 111 a 101 sin añadir recursos. Pero no alcanza para toda la demanda: 101 solicitudes quedan fuera. En el escenario +20 %, el faltante llega a 218. Si gerencia quiere cubrir más, tiene que ampliar horas o precio; el modelo no puede crear capacidad.

---

## Diapositiva 5 · Asistentes

**Kicker:** 04 · ASISTENTES

**Título:** Útiles si saben callar

**Text-to-SQL:** 32/32 consultas cerradas. 24 analíticas + 8 rechazos esperados. 0 respuestas no sustentadas.

**Documental:** 20/20 preguntas cerradas. 12 documentales + 8 abstenciones/rechazos. 0 respuestas no sustentadas.

**Controles:**
- Solo `SELECT` sobre vistas agregadas autorizadas.
- Bloqueo de identificadores, teléfonos, correos y listados individuales.
- Abstención ante evidencia insuficiente, futuro no observado o intención ambigua.
- Exclusión de documentos reemplazados; sin LLM ni generación libre.

**Límite:** El 100 % mide consistencia contra un catálogo cerrado, no generalización a preguntas nuevas. Antes de producción: reformulaciones no vistas, revisión de fallos y prueba con usuarios.

**Notas del expositor:**
Los asistentes no son un chatbot general. Son dos prototipos deterministas: uno documental con TF-IDF y reglas, y uno Text-to-SQL que solo genera SELECT sobre vistas agregadas. Ambos aciertan 100 % en baterías cerradas y, sobre todo, cero respuestas no sustentadas. El valor está en la abstención: cuando no hay evidencia, no inventan. Pero el catálogo se diseñó junto con el prototipo; no prueba generalización. La recomendación es usarlos para consultas internas agregadas y políticas vigentes, con revisión humana.

---

## Diapositiva 6 · Confianza

**Kicker:** 05 · CONFIANZA

**Título:** La confianza se construye mostrando lo que falla

**Modelo:** PR-AUC 0,143 · ROC-AUC 0,628 en prueba. Overfitting: entrenamiento 0,603 vs prueba 0,143. Priorizar, no automatizar.

**Control:** La base tiene 1/1/2 alertas internas. Límites preliminares; no operar como alarma automática.

**Datos:** 280 duplicados exactos · 25 estudios > 24 h · 42 primeras respuestas > 120 min. Cuarentena y bitácora, no borrado automático.

**Pendientes:** Subgrupos pequeños (n < 30), `controles_recepcion.csv` vacío y plazo de retención por definir.

**Notas del expositor:**
Esta diapositiva es la que sostiene la credibilidad del resto. Mostrar lo que no funciona: el modelo tiene overfitting; la base de control no es estable; hay duplicados y estudios imposibles; los subgrupos pequeños no permiten conclusiones de equidad; y falta completar controles de recepción y retención. Ninguna de estas fallas se esconde ni se imputa. La app las declara y las convierte en tareas de gobierno. Sin esta diapositiva, las demás serían una promesa; con ella, son una decisión informada.

---

## Diapositiva 7 · Cierre

**Kicker:** 06 · DECISIÓN

**Título:** Aprobar el plan, pilotar el contacto, supervisar el asistente

**Decisión 1 · Capacidad:** Aprobar 480 sesiones / 240 h y comunicar las 101 solicitudes no atendidas. Responsable: Coordinación Académica. Plazo: 0–30 días.

**Decisión 2 · Retención:** Autorizar un piloto con 177 contactos y grupo de comparación. Responsable: Gerencia Comercial + Analítica. Plazo: 0–30 días.

**Decisión 3 · Confianza:** Reconstruir la base de control y probar los asistentes con preguntas no vistas. Responsable: Calidad + Integración. Plazo: 30–60 días.

**Cierre:** Priorizar no es prometer. La evidencia alcanza para decidir con supervisión, no para automatizar.

**Notas del expositor:**
Cerrar con tres pedidos concretos, no con una lista de deseos. Primero, aprobar el plan de capacidad y hacer visible el faltante. Segundo, autorizar solo un piloto de retención, con comparación, para medir el efecto real en lugar de asumirlo. Tercero, invertir en confianza: base de control y evaluación independiente de asistentes. La frase final resume el tono: priorizar no es prometer. La app y el informe quedan como evidencia reproducible para auditoría y seguimiento.
