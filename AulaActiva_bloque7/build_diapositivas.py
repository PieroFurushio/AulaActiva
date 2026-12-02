"""Genera las 7 diapositivas de AulaActiva · Bloque 7.

El contenido narrativo está en diapositivas.md; este script lo convierte en un
PPTX 16:9 con notas del expositor y evidencia visual de resultados/.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
RES = ROOT / "resultados"
OUT = ROOT / "diapositivas.pptx"

# ---------------------------------------------------------------------------
# Sistema visual
# ---------------------------------------------------------------------------
NAVY = RGBColor(0x0B, 0x1F, 0x33)
NAVY_2 = RGBColor(0x12, 0x33, 0x4D)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
MINT = RGBColor(0x2E, 0xC4, 0xB6)
AMBER = RGBColor(0xF4, 0xA2, 0x61)
CORAL = RGBColor(0xE7, 0x6F, 0x51)
VIOLET = RGBColor(0x7B, 0x6C, 0xF6)
SLATE = RGBColor(0x5C, 0x6B, 0x7A)
LIGHT = RGBColor(0xF7, 0xF9, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE4, 0xEB, 0xF2)
PALE_TEAL = RGBColor(0xEC, 0xF8, 0xF6)
PALE_AMBER = RGBColor(0xFF, 0xF7, 0xEE)
PALE_CORAL = RGBColor(0xFF, 0xF3, 0xEF)
TEXT = RGBColor(0x1F, 0x2A, 0x37)
MUTED = RGBColor(0x7B, 0x8A, 0x99)
FONT = "Segoe UI"

SW, SH = 13.333, 7.5


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=12,
    bold=False,
    color=TEXT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font=FONT,
    line_spacing=1.0,
    space_after=0,
    margin=0,
    italic=False,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = anchor
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        for run in p.runs:
            run.font.name = font
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.italic = italic
            run.font.color.rgb = color
    return box


def add_rect(
    slide,
    x,
    y,
    w,
    h,
    fill=WHITE,
    line=None,
    radius=False,
    line_width=0.75,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    shape.shadow.inherit = False
    if radius:
        try:
            shape.adjustments[0] = 0.08
        except Exception:
            pass
    return shape


def add_circle(slide, x, y, d, fill, text=None, text_color=WHITE, size=11):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    if text is not None:
        tf = shape.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.text = text
        p.alignment = PP_ALIGN.CENTER
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = True
            run.font.color.rgb = text_color
    return shape


def add_tag(slide, x, y, w, h, text, fill, color=WHITE, size=9, bold=True):
    add_rect(slide, x, y, w, h, fill=fill, radius=True)
    add_text(slide, x, y + 0.02, w, h - 0.02, text, size=size, bold=bold, color=color, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def add_brand(slide, dark=False):
    brand_color = WHITE if dark else NAVY
    add_text(slide, 0.65, 0.28, 3.0, 0.35, "AulaActiva", size=14, bold=True, color=brand_color)
    add_text(slide, 10.35, 0.3, 2.3, 0.25, "BLOQUE 7", size=8, bold=True, color=MINT if dark else TEAL, align=PP_ALIGN.RIGHT)


def add_header(slide, kicker, title):
    add_brand(slide)
    add_text(slide, 0.65, 0.66, 8.0, 0.28, kicker, size=8.5, bold=True, color=TEAL)
    add_text(slide, 0.65, 0.94, 11.9, 0.62, title, size=27, bold=True, color=NAVY)
    add_rect(slide, 0.65, 1.58, 12.0, 0.012, fill=BORDER)


def add_footer(slide, number, source="Fuente: resultados/ · resumen_resultados.json · notebook UWU.ipynb"):
    add_rect(slide, 0.65, 7.12, 12.0, 0.008, fill=BORDER)
    add_text(slide, 0.65, 7.18, 9.7, 0.2, source, size=7.5, color=MUTED)
    add_text(slide, 11.18, 7.18, 1.5, 0.2, f"{number:02d} / 07", size=7.5, bold=True, color=SLATE, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def fit_image(slide, path, x, y, w, h):
    """Inserta una imagen sin deformarla dentro de una caja."""
    with Image.open(path) as img:
        iw, ih = img.size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    left = x + (w - nw) / 2
    top = y + (h - nh) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(nw), height=Inches(nh))


def metric_card(slide, x, y, w, h, value, label, note="", accent=TEAL, fill=WHITE, value_size=24):
    add_rect(slide, x, y, w, h, fill=fill, line=BORDER, radius=True)
    add_rect(slide, x, y, 0.07, h, fill=accent)
    add_text(slide, x + 0.2, y + 0.13, w - 0.35, 0.26, label.upper(), size=7.5, bold=True, color=SLATE)
    add_text(slide, x + 0.2, y + 0.34, w - 0.35, 0.45, value, size=value_size, bold=True, color=NAVY)
    if note:
        add_text(slide, x + 0.2, y + 0.82, w - 0.35, h - 0.9, note, size=8.3, color=SLATE, line_spacing=1.06)


def bullet(slide, x, y, w, text, accent=TEAL, size=9.5, h=0.3):
    add_circle(slide, x, y + 0.06, 0.08, accent)
    add_text(slide, x + 0.17, y, w - 0.17, h, text, size=size, color=TEXT, line_spacing=1.05)


def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # 1 · Portada
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    add_rect(s, 8.7, -1.5, 5.8, 5.8, fill=NAVY_2, radius=True)
    add_rect(s, 10.4, 4.4, 4.7, 4.7, fill=RGBColor(0x0E, 0x3B, 0x46), radius=True)
    add_rect(s, 0.8, 1.26, 1.4, 0.06, fill=MINT)
    add_brand(s, dark=True)
    add_text(s, 0.8, 1.55, 10.4, 0.3, "BLOQUE 7 · DESPLIEGUE ANALÍTICO · SEMANA 14", size=9, bold=True, color=MINT)
    add_text(s, 0.8, 1.9, 10.8, 1.4, "De la evidencia a una\ndecisión supervisada", size=42, bold=True, color=WHITE, line_spacing=1.0)
    add_text(
        s,
        0.82,
        3.52,
        9.8,
        0.6,
        "Retención, capacidad y asistentes con límites explícitos.",
        size=17,
        color=RGBColor(0xD8, 0xE3, 0xEC),
    )
    badges = [
        (0.82, 2.55, "1 185 elegibles"),
        (3.45, 2.95, "1 057 con consentimiento"),
        (6.55, 2.25, "480 tutorías"),
        (8.95, 2.15, "0 LLM en producción"),
    ]
    for x, w, text in badges:
        add_tag(s, x, 4.35, w, 0.38, text, RGBColor(0x1A, 0x40, 0x57), RGBColor(0xE8, 0xF1, 0xF5), size=9)
    add_text(s, 0.82, 6.45, 11.4, 0.45, "La app no reentrena ni contacta personas: convierte 32 artefactos en una decisión revisable.", size=10.5, color=RGBColor(0xB8, 0xCA, 0xD8))
    add_text(s, 11.18, 7.18, 1.5, 0.2, "01 / 07", size=7.5, bold=True, color=RGBColor(0x8F, 0xA8, 0xBA), align=PP_ALIGN.RIGHT)
    add_notes(s, NOTES[0])

    # ------------------------------------------------------------------
    # 2 · Marco
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "01 · EL MARCO", "El problema no es falta de datos. Es decidir con límites.")

    add_rect(s, 0.65, 1.82, 7.25, 4.18, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 0.92, 2.0, 4.2, 0.25, "EMBUDO DE CONTACTO", size=7.5, bold=True, color=SLATE)
    funnel = [
        ("Elegibles", 1185, 4.25, NAVY),
        ("Con consentimiento", 1057, 3.78, TEAL),
        ("Alto riesgo (p ≥ 0,08)", 460, 1.65, MINT),
        ("Contactables", 414, 1.49, VIOLET),
        ("Contactos propuestos", 177, 0.64, AMBER),
    ]
    y = 2.42
    for label, value, width, color in funnel:
        add_text(s, 0.92, y + 0.03, 1.75, 0.28, label, size=8.5, color=SLATE)
        add_rect(s, 2.72, y + 0.045, width, 0.25, fill=color, radius=True)
        add_text(s, 2.72 + width + 0.08, y, 0.85, 0.3, f"{value:,}".replace(",", " "), size=10.5, bold=True, color=NAVY)
        y += 0.53
    add_rect(s, 0.92, 5.18, 6.65, 0.012, fill=BORDER)
    add_text(s, 0.92, 5.33, 6.55, 0.45, "La lista se reduce por diseño: consentimiento, riesgo y valor neto. No por falta de datos.", size=9.3, color=SLATE, line_spacing=1.08)

    add_rect(s, 8.2, 1.82, 4.45, 4.18, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 8.47, 2.0, 3.3, 0.25, "TRES DECISIONES", size=7.5, bold=True, color=SLATE)
    decisions = [
        ("01", "Retención", "A quién contactar y con qué valor esperado.", TEAL),
        ("02", "Capacidad", "Cuánto cabe en 240 horas y qué queda fuera.", AMBER),
        ("03", "Asistentes", "Qué preguntar y cuándo deben callar.", VIOLET),
    ]
    yy = 2.4
    for num, title, body, accent in decisions:
        add_circle(s, 8.47, yy, 0.42, accent, num, size=9)
        add_text(s, 9.05, yy - 0.02, 3.2, 0.28, title, size=11.5, bold=True, color=NAVY)
        add_text(s, 9.05, yy + 0.27, 3.25, 0.5, body, size=9, color=SLATE, line_spacing=1.05)
        yy += 1.08

    add_rect(s, 0.65, 6.18, 12.0, 0.7, fill=PALE_AMBER, line=RGBColor(0xF8, 0xD9, 0xBE), radius=True)
    add_rect(s, 0.65, 6.18, 0.07, 0.7, fill=CORAL)
    add_text(s, 0.92, 6.29, 11.5, 0.45, "Advertencia: en prueba el modelo obtiene PR-AUC 0,143 y ROC-AUC 0,628. Prioriza revisión; no decide solo.", size=10.2, bold=True, color=RGBColor(0x8A, 0x42, 0x26))
    add_footer(s, 2)
    add_notes(s, NOTES[1])

    # ------------------------------------------------------------------
    # 3 · Retención
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "02 · RETENCIÓN", "Menos mensajes, más valor (bajo un supuesto)")

    add_rect(s, 0.65, 1.82, 7.75, 4.18, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 0.92, 2.0, 5.0, 0.25, "POLÍTICA ACTUAL REPARADA vs. PROPUESTA", size=7.5, bold=True, color=SLATE)
    add_text(s, 1.0, 2.35, 2.0, 0.22, "Actual reparada", size=8, color=SLATE)
    add_text(s, 4.3, 2.35, 2.0, 0.22, "Propuesta", size=8, color=SLATE)

    def comparison_row(y, label, left_value, right_value, delta, accent_left, accent_right):
        add_text(s, 1.0, y, 1.45, 0.3, label, size=9, bold=True, color=NAVY)
        add_rect(s, 2.65, y - 0.04, 1.62, 0.86, fill=accent_left, radius=True)
        add_text(s, 2.65, y + 0.08, 1.62, 0.42, left_value, size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_text(s, 4.37, y + 0.08, 0.5, 0.42, "→", size=22, bold=True, color=SLATE, align=PP_ALIGN.CENTER)
        add_rect(s, 4.98, y - 0.04, 1.62, 0.86, fill=accent_right, radius=True)
        add_text(s, 4.98, y + 0.08, 1.62, 0.42, right_value, size=17, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_tag(s, 6.8, y + 0.15, 1.2, 0.42, delta, PALE_TEAL, TEAL, size=10)

    comparison_row(2.8, "Mensajes", "615", "177", "−438", CORAL, TEAL)
    comparison_row(3.98, "Valor neto", "−S/ 316", "+S/ 125", "+S/ 441", CORAL, TEAL)
    add_rect(s, 0.92, 5.1, 6.9, 0.012, fill=BORDER)
    add_text(s, 0.92, 5.24, 7.15, 0.5, "La propuesta reduce 438 mensajes y pasa de valor negativo a positivo con el mismo supuesto de efecto del 2 %.", size=9.3, color=SLATE, line_spacing=1.06)

    add_rect(s, 8.65, 1.82, 4.0, 4.18, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 8.92, 2.0, 3.2, 0.25, "CONDICIONES", size=7.5, bold=True, color=SLATE)
    conditions = [
        "0 contactos sin consentimiento.",
        "Umbral 0,08 elegido solo en validación.",
        "414 contactables de alto riesgo; 177 con valor neto positivo.",
        "El efecto del 2 % es un supuesto, no una mejora causal demostrada.",
    ]
    yy = 2.45
    for item in conditions:
        bullet(s, 8.92, yy, 3.45, item, accent=CORAL if "supuesto" in item else TEAL, size=9.3, h=0.7)
        yy += 0.72
    add_rect(s, 8.92, 5.42, 3.35, 0.38, fill=PALE_TEAL, radius=True)
    add_text(s, 9.05, 5.47, 3.1, 0.28, "Recomendación: piloto con grupo de comparación", size=8.6, bold=True, color=TEAL)

    add_rect(s, 0.65, 6.18, 12.0, 0.7, fill=PALE_AMBER, line=RGBColor(0xF8, 0xD9, 0xBE), radius=True)
    add_rect(s, 0.65, 6.18, 0.07, 0.7, fill=AMBER)
    add_text(s, 0.92, 6.29, 11.5, 0.45, "Decisión responsable: autorizar un piloto con las 177 personas; no ejecutar un envío masivo ni prometer retención.", size=10.2, bold=True, color=RGBColor(0x8A, 0x42, 0x26))
    add_footer(s, 3)
    add_notes(s, NOTES[2])

    # ------------------------------------------------------------------
    # 4 · Capacidad
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "03 · CAPACIDAD", "240 horas no alcanzan para toda la demanda")

    add_rect(s, 0.65, 1.82, 8.35, 4.18, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 0.92, 2.0, 4.5, 0.25, "DEMANDA vs. SESIONES ASIGNADAS", size=7.5, bold=True, color=SLATE)
    add_rect(s, 6.0, 2.05, 0.13, 0.13, fill=RGBColor(0xC9, 0xD3, 0xDC))
    add_text(s, 6.17, 1.99, 1.25, 0.24, "Demanda", size=8, color=SLATE)
    add_rect(s, 7.15, 2.05, 0.13, 0.13, fill=TEAL)
    add_text(s, 7.32, 1.99, 1.2, 0.24, "Asignado", size=8, color=SLATE)

    baseline = 5.25
    max_h = 2.85
    groups = [
        ("Datos y Analítica", 221, 140, 81, 1.3),
        ("Gestión y Liderazgo", 200, 180, 20, 3.45),
        ("Idiomas y Comunicación", 160, 160, 0, 5.72),
    ]
    for label, demand, assigned, unmet, gx in groups:
        dh = demand / 240 * max_h
        ah = assigned / 240 * max_h
        add_rect(s, gx, baseline - dh, 0.62, dh, fill=RGBColor(0xC9, 0xD3, 0xDC))
        add_rect(s, gx + 0.72, baseline - ah, 0.62, ah, fill=TEAL)
        add_text(s, gx - 0.05, baseline - dh - 0.3, 0.72, 0.22, str(demand), size=8.5, bold=True, color=SLATE, align=PP_ALIGN.CENTER)
        add_text(s, gx + 0.67, baseline - ah - 0.3, 0.72, 0.22, str(assigned), size=8.5, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
        add_text(s, gx - 0.15, baseline + 0.08, 1.7, 0.25, label, size=8.2, color=NAVY, align=PP_ALIGN.CENTER)
        add_text(s, gx - 0.15, baseline + 0.38, 1.7, 0.25, f"{unmet} sin atender" if unmet else "0 sin atender", size=8.2, bold=True, color=CORAL if unmet else TEAL, align=PP_ALIGN.CENTER)
    add_rect(s, 1.05, baseline, 6.45, 0.008, fill=SLATE)
    add_text(s, 0.92, 5.92, 7.7, 0.28, "Total: 581 solicitadas · 480 asignadas · 101 sin atender (17,4 %).", size=9.5, bold=True, color=NAVY)

    add_rect(s, 9.2, 1.82, 3.45, 4.18, fill=WHITE, line=BORDER, radius=True)
    metric_card(s, 9.42, 2.04, 1.45, 1.08, "480", "Sesiones", accent=TEAL)
    metric_card(s, 10.98, 2.04, 1.45, 1.08, "240 h", "Capacidad", accent=TEAL)
    metric_card(s, 9.42, 3.27, 1.45, 1.08, "101", "Sin atender", accent=CORAL)
    metric_card(s, 10.98, 3.27, 1.45, 1.08, "S/ 9 860", "Margen", accent=MINT, value_size=18)
    add_text(s, 9.42, 4.55, 2.95, 0.24, "Actual reparada: margen S/ 9 158 · faltante 111.", size=8.2, color=SLATE, line_spacing=1.05)
    add_text(s, 9.42, 4.95, 2.95, 0.24, "Costo S/ 11 740 < presupuesto S/ 12 000.", size=8.2, color=SLATE, line_spacing=1.05)

    add_rect(s, 0.65, 6.18, 12.0, 0.7, fill=PALE_TEAL, line=RGBColor(0xC9, 0xE8, 0xE4), radius=True)
    add_rect(s, 0.65, 6.18, 0.07, 0.7, fill=TEAL)
    add_text(s, 0.92, 6.28, 11.45, 0.48, "Reasignación: Datos −66 · Gestión +22 · Idiomas +54. Con demanda +20 %, el faltante sube a 218: la restricción es capacidad, no presupuesto.", size=9.9, bold=True, color=RGBColor(0x0B, 0x5A, 0x59))
    add_footer(s, 4)
    add_notes(s, NOTES[3])

    # ------------------------------------------------------------------
    # 5 · Asistentes
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "04 · ASISTENTES", "Útiles si saben callar")

    add_rect(s, 0.65, 1.82, 3.78, 2.58, fill=WHITE, line=BORDER, radius=True)
    add_rect(s, 0.65, 1.82, 0.07, 2.58, fill=TEAL)
    add_text(s, 0.92, 2.02, 3.2, 0.25, "TEXT-TO-SQL", size=7.5, bold=True, color=SLATE)
    add_text(s, 0.92, 2.28, 3.1, 0.55, "32/32", size=29, bold=True, color=TEAL)
    add_text(s, 0.92, 2.83, 3.2, 0.22, "consultas cerradas", size=8.6, color=SLATE)
    add_rect(s, 0.92, 3.22, 1.75, 0.16, fill=TEAL, radius=True)
    add_rect(s, 2.67, 3.22, 1.45, 0.16, fill=AMBER, radius=True)
    add_text(s, 0.92, 3.45, 1.7, 0.22, "24 analíticas", size=7.8, color=SLATE)
    add_text(s, 2.67, 3.45, 1.45, 0.22, "8 rechazos", size=7.8, color=SLATE)
    add_text(s, 0.92, 3.78, 3.2, 0.3, "0 respuestas no sustentadas", size=8.4, bold=True, color=NAVY)

    add_rect(s, 4.65, 1.82, 3.78, 2.58, fill=WHITE, line=BORDER, radius=True)
    add_rect(s, 4.65, 1.82, 0.07, 2.58, fill=VIOLET)
    add_text(s, 4.92, 2.02, 3.2, 0.25, "DOCUMENTAL", size=7.5, bold=True, color=SLATE)
    add_text(s, 4.92, 2.28, 3.1, 0.55, "20/20", size=29, bold=True, color=VIOLET)
    add_text(s, 4.92, 2.83, 3.2, 0.22, "preguntas cerradas", size=8.6, color=SLATE)
    add_rect(s, 4.92, 3.22, 1.75, 0.16, fill=VIOLET, radius=True)
    add_rect(s, 6.67, 3.22, 1.25, 0.16, fill=AMBER, radius=True)
    add_text(s, 4.92, 3.45, 1.7, 0.22, "12 documentales", size=7.8, color=SLATE)
    add_text(s, 6.67, 3.45, 1.25, 0.22, "8 abstenciones", size=7.8, color=SLATE)
    add_text(s, 4.92, 3.78, 3.2, 0.3, "0 respuestas no sustentadas", size=8.4, bold=True, color=NAVY)

    add_rect(s, 0.65, 4.62, 7.78, 1.28, fill=NAVY, radius=True)
    add_text(s, 0.94, 4.78, 2.2, 0.45, "0", size=23, bold=True, color=MINT)
    add_text(s, 1.28, 4.85, 2.0, 0.34, "LLM ejecutado", size=8.2, color=RGBColor(0xD8, 0xE3, 0xEC))
    add_text(s, 3.05, 4.78, 2.2, 0.45, "0", size=23, bold=True, color=MINT)
    add_text(s, 3.39, 4.85, 2.15, 0.34, "respuestas no sustentadas", size=8.2, color=RGBColor(0xD8, 0xE3, 0xEC))
    add_text(s, 5.8, 4.78, 2.4, 0.45, "100 %", size=23, bold=True, color=MINT)
    add_text(s, 6.48, 4.85, 1.7, 0.34, "batería cerrada", size=8.2, color=RGBColor(0xD8, 0xE3, 0xEC))

    add_rect(s, 8.65, 1.82, 4.0, 4.08, fill=WHITE, line=BORDER, radius=True)
    add_text(s, 8.92, 2.0, 3.2, 0.25, "GUARDRAILS", size=7.5, bold=True, color=SLATE)
    guardrails = [
        ("Solo SELECT", "sobre vistas agregadas autorizadas."),
        ("Sin datos personales", "bloqueo de IDs, teléfonos, correos y listados."),
        ("Abstención", "sin evidencia, futuro no observado o ambigüedad."),
        ("Documentos vigentes", "excluye versiones reemplazadas; sin LLM."),
    ]
    yy = 2.42
    for title, body in guardrails:
        add_circle(s, 8.92, yy + 0.01, 0.32, TEAL, "✓", size=8)
        add_text(s, 9.34, yy - 0.02, 3.05, 0.26, title, size=9.5, bold=True, color=NAVY)
        add_text(s, 9.34, yy + 0.23, 3.05, 0.45, body, size=8.3, color=SLATE, line_spacing=1.02)
        yy += 0.8

    add_rect(s, 0.65, 6.18, 12.0, 0.7, fill=PALE_AMBER, line=RGBColor(0xF8, 0xD9, 0xBE), radius=True)
    add_rect(s, 0.65, 6.18, 0.07, 0.7, fill=AMBER)
    add_text(s, 0.92, 6.28, 11.45, 0.48, "Batería cerrada: mide consistencia contra un catálogo, no generalización. Antes de producción: preguntas no vistas, revisión de fallos y usuarios.", size=9.5, bold=True, color=RGBColor(0x8A, 0x42, 0x26))
    add_footer(s, 5)
    add_notes(s, NOTES[4])

    # ------------------------------------------------------------------
    # 6 · Confianza
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "05 · CONFIANZA", "La confianza se construye mostrando lo que falla")

    metric_card(s, 0.65, 1.8, 3.82, 1.5, "0,143", "PR-AUC en prueba", "ROC-AUC 0,628 · overfitting: 0,603 en train.", accent=CORAL)
    metric_card(s, 4.74, 1.8, 3.82, 1.5, "1 / 1 / 2", "Alertas en la base", "Límites preliminares; no operar como alarma automática.", accent=AMBER)
    metric_card(s, 8.83, 1.8, 3.82, 1.5, "280", "Duplicados exactos", "25 estudios > 24 h · 42 respuestas > 120 min.", accent=VIOLET)

    add_text(s, 0.65, 3.45, 6.0, 0.24, "CURVAS ROC / PR EN PRUEBA", size=7.4, bold=True, color=SLATE)
    fit_image(s, RES / "churn_curvas_roc_pr.png", 0.65, 3.66, 6.0, 2.05)
    add_text(s, 0.65, 5.78, 6.0, 0.22, "El modelo ordena parte del riesgo, pero falla en precisión fuera de muestra.", size=7.8, color=SLATE)

    add_text(s, 6.95, 3.45, 5.7, 0.24, "CARTA DE CONTROL · IDIOMAS Y COMUNICACIÓN", size=7.4, bold=True, color=SLATE)
    fit_image(s, RES / "control_3.png", 6.95, 3.66, 5.7, 2.05)
    add_text(s, 6.95, 5.78, 5.7, 0.22, "Señal para revisar, no prueba de falla ni autorización automática.", size=7.8, color=SLATE)

    add_rect(s, 0.65, 6.2, 12.0, 0.65, fill=PALE_CORAL, line=RGBColor(0xF6, 0xD0, 0xC6), radius=True)
    add_rect(s, 0.65, 6.2, 0.07, 0.65, fill=CORAL)
    add_text(s, 0.92, 6.29, 11.5, 0.45, "Pendientes: subgrupos con n < 30 · controles_recepcion.csv vacío · plazo de retención por definir. No se imputan datos.", size=9.1, bold=True, color=RGBColor(0x8A, 0x42, 0x26))
    add_footer(s, 6)
    add_notes(s, NOTES[5])

    # ------------------------------------------------------------------
    # 7 · Cierre
    # ------------------------------------------------------------------
    s = prs.slides.add_slide(blank)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT
    add_header(s, "06 · DECISIÓN", "Aprobar el plan, pilotar el contacto, supervisar el asistente")

    actions = [
        ("01", "CAPACIDAD", "Aprobar 480 sesiones / 240 h y comunicar las 101 solicitudes no atendidas.", "Coordinación Académica", "0–30 días", TEAL),
        ("02", "RETENCIÓN", "Autorizar un piloto con 177 contactos y grupo de comparación.", "Gerencia Comercial + Analítica", "0–30 días", AMBER),
        ("03", "CONFIANZA", "Reconstruir la base de control y probar los asistentes con preguntas no vistas.", "Calidad + Integración", "30–60 días", VIOLET),
    ]
    for i, (num, title, body, owner, deadline, accent) in enumerate(actions):
        x = 0.65 + i * 4.1
        add_rect(s, x, 1.82, 3.82, 3.42, fill=WHITE, line=BORDER, radius=True)
        add_rect(s, x, 1.82, 3.82, 0.08, fill=accent)
        add_text(s, x + 0.25, 2.08, 0.5, 0.3, num, size=10, bold=True, color=accent)
        add_text(s, x + 0.25, 2.4, 3.25, 0.28, title, size=8.2, bold=True, color=SLATE)
        add_text(s, x + 0.25, 2.78, 3.25, 1.05, body, size=12.2, bold=True, color=NAVY, line_spacing=1.1)
        add_rect(s, x + 0.25, 4.08, 3.2, 0.01, fill=BORDER)
        add_text(s, x + 0.25, 4.23, 3.2, 0.22, "RESPONSABLE", size=7, bold=True, color=SLATE)
        add_text(s, x + 0.25, 4.46, 3.2, 0.3, owner, size=8.7, color=TEXT)
        add_text(s, x + 0.25, 4.86, 3.2, 0.22, "PLAZO", size=7, bold=True, color=SLATE)
        add_text(s, x + 0.25, 5.06, 3.2, 0.26, deadline, size=9.2, bold=True, color=accent)

    add_rect(s, 0.65, 5.55, 12.0, 0.98, fill=NAVY, radius=True)
    add_text(s, 0.98, 5.69, 4.3, 0.45, "Priorizar no es prometer.", size=18, bold=True, color=WHITE)
    add_text(s, 4.95, 5.75, 7.4, 0.5, "La evidencia alcanza para decidir con supervisión, no para automatizar.", size=11.2, color=RGBColor(0xD8, 0xE3, 0xEC))
    add_text(s, 0.65, 6.7, 11.8, 0.28, "Decisión de hoy: aprobar el plan y el piloto; no escalar contacto ni automatizar alertas.", size=9, bold=True, color=TEAL)
    add_footer(s, 7)
    add_notes(s, NOTES[6])

    prs.save(OUT)
    print(f"Generado: {OUT} ({len(prs.slides)} diapositivas)")


NOTES = [
    "Abrir con la idea central: no venimos a presentar un modelo perfecto, sino una forma de decidir con evidencia y con límites. La app del Bloque 7 es una capa de lectura sobre los resultados del notebook. No consulta Mongo, no reentrena y no envía mensajes. Al final de la presentación, gerencia debe tomar tres decisiones: aprobar el plan de capacidad, autorizar un piloto de retención y mantener el asistente en consultas agregadas con supervisión.",
    "Explicar el embudo: de 1 185 elegibles, 1 057 dieron consentimiento; 460 superan el umbral 0,08; 414 son contactables; y la regla de valor neto positivo reduce la lista a 177. Cada filtro tiene una razón: privacidad, riesgo y economía. La advertencia es deliberada: el modelo tiene desempeño limitado fuera de muestra. No se debe usar para automatizar contactos. La pregunta no es si el modelo es bueno, sino qué decisión permite tomar con supervisión.",
    "La política actual reparada envía 615 mensajes y, con el mismo supuesto del 2 %, destruye valor: menos S/ 316. La propuesta reduce a 177 personas con consentimiento y valor neto positivo, y obtiene más S/ 125. La diferencia es S/ 441, pero no es una ganancia demostrada: es una simulación. Insistir en que el umbral se eligió en validación y que la prueba no se usó para ajustarlo. La decisión responsable es un piloto con grupo de comparación; no un envío masivo.",
    "La decisión más sólida es la de capacidad: el plan es factible, usa 240 horas completas, cuesta S/ 11 740 y deja margen de S/ 9 860. Frente a la política actual reparada, mejora el margen en S/ 702 y reduce el faltante de 111 a 101 sin añadir recursos. Pero no alcanza para toda la demanda: 101 solicitudes quedan fuera. En el escenario +20 %, el faltante llega a 218. Si gerencia quiere cubrir más, tiene que ampliar horas o precio; el modelo no puede crear capacidad.",
    "Los asistentes no son un chatbot general. Son dos prototipos deterministas: uno documental con TF-IDF y reglas, y uno Text-to-SQL que solo genera SELECT sobre vistas agregadas. Ambos aciertan 100 % en baterías cerradas y, sobre todo, cero respuestas no sustentadas. El valor está en la abstención: cuando no hay evidencia, no inventan. Pero el catálogo se diseñó junto con el prototipo; no prueba generalización. La recomendación es usarlos para consultas internas agregadas y políticas vigentes, con revisión humana.",
    "Esta diapositiva es la que sostiene la credibilidad del resto. Mostrar lo que no funciona: el modelo tiene overfitting; la base de control no es estable; hay duplicados y estudios imposibles; los subgrupos pequeños no permiten conclusiones de equidad; y falta completar controles de recepción y retención. Ninguna de estas fallas se esconde ni se imputa. La app las declara y las convierte en tareas de gobierno. Sin esta diapositiva, las demás serían una promesa; con ella, son una decisión informada.",
    "Cerrar con tres pedidos concretos, no con una lista de deseos. Primero, aprobar el plan de capacidad y hacer visible el faltante. Segundo, autorizar solo un piloto de retención, con comparación, para medir el efecto real en lugar de asumirlo. Tercero, invertir en confianza: base de control y evaluación independiente de asistentes. La frase final resume el tono: priorizar no es prometer. La app y el informe quedan como evidencia reproducible para auditoría y seguimiento.",
]


if __name__ == "__main__":
    build()
