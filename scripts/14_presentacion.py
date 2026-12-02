"""Genera la presentacion de resultados (pptx con notas del orador) y su guion en markdown.

    $env:FIG_TEMA="scj"; $env:PYTHONPATH="src;."; python scripts/10_figuras_finales.py     # figuras con la paleta de la SDSCJ
    $env:PYTHONPATH="src;."; python scripts/14_presentacion.py                             # pptx + guion

Salida: docs/presentacion/presentacion_resultados.pptx y docs/presentacion/guion_presentacion.md
Colores: paleta publica de scj.gov.co (variables CSS): rosa #D13064, vino #5C182E, gris #575756, azul GOV.CO #3366CC.
No usa el logo de la entidad y lo dice en pantalla: es un proyecto independiente, no un producto oficial.
Requiere: python-pptx, Pillow.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "reports" / "figuras_presentacion"
OUT = RAIZ / "docs" / "presentacion"
OUT.mkdir(parents=True, exist_ok=True)

# paleta SDSCJ (scj.gov.co) --------------------------------------------------------------------------------
VINO, ROSA, ROSA_OSC, AZUL = "5C182E", "D13064", "96274A", "3366CC"
GRIS_TXT, GRIS_SUAVE, GRIS_FONDO, GRIS_BORDE = "575756", "F2F2F2", "EAECEF", "D4D2DB"
TINTA, BLANCO, ROSA_CLARO = "212529", "FFFFFF", "F6D3DF"
FUENTE = "Arial"
REPO = "github.com/adrianfelipe812/bogota-crime-forecast-to-decision"
AUTOR = "Adrian Felipe Grateron Ramirez"
PIE = f"{AUTOR} · Seguridad en Bogotá: del pronóstico a la decisión"

W, H = 13.333, 7.5


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
GUION = []          # (n, titulo, tiempo, en_pantalla, notas)


# ---- utilidades ----------------------------------------------------------------------------------------------
def fondo(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = rgb(color)


def caja(slide, x, y, w, h, fill=None, line=None, redondeada=True, nombre=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if redondeada else MSO_SHAPE.RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    if redondeada:
        s.adjustments[0] = 0.04
    if fill:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(1)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if nombre:
        s.name = nombre
    return s


def texto(slide, x, y, w, h, parrafos, size=16, color=TINTA, bold=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, vinetas=False, espacio=6, nombre=None):
    """parrafos: str o lista; cada item es str o lista de (texto, {bold,color,size})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = anchor
    if isinstance(parrafos, str):
        parrafos = [parrafos]
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(espacio)
        runs = [(par, {})] if isinstance(par, str) else par
        for t, o in runs:
            r = p.add_run()
            r.text = t
            r.font.name = FUENTE
            r.font.size = Pt(o.get("size", size))
            r.font.bold = o.get("bold", bold)
            r.font.color.rgb = rgb(o.get("color", color))
        if vinetas:
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.28)))); pPr.set("indent", str(-int(Inches(0.28))))
            bu = pPr.makeelement(qn("a:buChar"), {"char": "•"})
            pPr.append(bu)
    if nombre:
        tb.name = nombre
    return tb


def circulo_num(slide, x, y, d, n, fill=ROSA, color=BLANCO, size=16):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid(); c.fill.fore_color.rgb = rgb(fill); c.line.fill.background(); c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(n); r.font.name = FUENTE; r.font.size = Pt(size); r.font.bold = True
    r.font.color.rgb = rgb(color)
    return c


def imagen(slide, nombre, x, y, w, h, alt):
    """Inserta la imagen ajustada (sin deformar) dentro del recuadro x,y,w,h, centrada."""
    ruta = FIG / nombre
    iw, ih = Image.open(ruta).size
    esc = min(w / iw, h / ih)
    pw, ph = iw * esc, ih * esc
    pic = slide.shapes.add_picture(str(ruta), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic


def pie(slide, n, oscuro=False):
    c = "D9B5C2" if oscuro else GRIS_TXT
    texto(slide, 0.6, 7.05, 10.5, 0.3, PIE, size=10, color=c, nombre="pie")
    texto(slide, 11.9, 7.05, 0.85, 0.3, str(n), size=10, color=c, align=PP_ALIGN.RIGHT, nombre="numero")


def notas(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt


def titulo(slide, kicker, t):
    texto(slide, 0.6, 0.42, 12.1, 0.3, kicker.upper(), size=12, color=ROSA_OSC, bold=True, nombre="kicker")
    texto(slide, 0.6, 0.72, 12.1, 0.8, t, size=28, color=VINO, bold=True, anchor=MSO_ANCHOR.TOP, nombre="titulo")


def registrar(n, t, tiempo, pantalla, nota):
    GUION.append((n, t, tiempo, pantalla, nota))


def nueva():
    s = prs.slides.add_slide(BLANK)
    fondo(s, BLANCO)
    return s


def slide_figura(n, kicker, t, fig, alt, bullets, mensaje, tiempo, nota, ancho_fig=8.3):
    s = nueva()
    titulo(s, kicker, t)
    caja(s, 0.6, 1.65, ancho_fig, 5.1, fill=BLANCO, line=GRIS_BORDE)
    imagen(s, fig, 0.7, 1.72, ancho_fig - 0.2, 4.96, alt)
    x = 0.6 + ancho_fig + 0.3
    w = W - x - 0.6
    texto(s, x, 1.65, w, 0.35, "LO QUE ENCONTRÉ", size=12, color=GRIS_TXT, bold=True)
    texto(s, x, 2.05, w, 3.0, bullets, size=15, vinetas=True, espacio=8)
    caja(s, x, 5.2, w, 1.55, fill=VINO)
    texto(s, x + 0.12, 5.28, w - 0.24, 1.4, mensaje, size=15, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    pie(s, n)
    notas(s, nota)
    registrar(n, t, tiempo, [kicker] + bullets + ["Mensaje: " + mensaje], nota)
    return s


# =================================================================================================================
# 1. Portada
s = prs.slides.add_slide(BLANK); fondo(s, VINO)
texto(s, 0.7, 0.9, 7.2, 0.35, "PRESENTACIÓN DE RESULTADOS", size=13, color="F2B8CB", bold=True)
texto(s, 0.7, 1.45, 7.0, 2.4, "Seguridad en Bogotá: del pronóstico a la decisión", size=38, color=BLANCO, bold=True)
texto(s, 0.7, 3.95, 6.9, 1.2, "Qué se puede predecir del hurto registrado, qué decisión mejora y de qué dato me puedo fiar",
      size=18, color="F3DCE5")
texto(s, 0.7, 5.5, 7, 0.4, AUTOR, size=16, color=BLANCO, bold=True)
texto(s, 0.7, 5.9, 7, 0.4, REPO, size=13, color="F2B8CB")
texto(s, 0.7, 6.55, 7.3, 0.6, "Proyecto independiente de portafolio; no es un producto oficial de la SDSCJ. Datos: SDSCJ/SIEDCO.",
      size=11, color="D9B5C2")
caja(s, 8.2, 1.2, 4.55, 4.9, fill=BLANCO)
imagen(s, "fig01_serie_historica.png", 8.3, 1.3, 4.35, 4.7, "Serie mensual del hurto a personas registrado, 2018 a 2026")
nota1 = ("(Tiempo: 1 minuto.) Buenos días. Voy a presentar un proyecto en el que quise ir más allá de pronosticar el hurto en Bogotá: "
         "quise preguntarme qué decisión se mejora con ese pronóstico y hasta qué punto puedo fiarme del dato con el que lo hago. "
         "Aviso desde el principio dos cosas: es un proyecto independiente, que usa datos públicos de la Secretaría de Seguridad, no un producto oficial; "
         "y trabajé con lo que se llama hurto registrado, es decir, denunciado, no con el delito real. Esa diferencia va a aparecer varias veces. "
         "El código, los informes y esta presentación están en el repositorio de GitHub que ven en pantalla.")
notas(s, nota1)
registrar(1, "Portada", "1 min", ["Título, autor, repositorio", "Aviso: proyecto independiente, no oficial"], nota1)

# 2. La pregunta
s = nueva(); titulo(s, "El problema", "Tres preguntas, no una")
tarjetas = [("1", "Pronosticar", "¿Cuánto hurto registrado habrá por localidad y mes, y con qué margen de error?"),
            ("2", "Decidir", "Con un presupuesto fijo, ¿cómo repartir recursos cuando el pronóstico se equivoca?"),
            ("3", "Auditar el dato", "¿Puedo fiarme del registro, o estoy reforzando un sesgo?")]
for i, (n_, h_, d_) in enumerate(tarjetas):
    x = 0.6 + i * 4.1
    caja(s, x, 1.85, 3.9, 3.7, fill=GRIS_SUAVE)
    circulo_num(s, x + 0.3, 2.15, 0.65, n_, size=20)
    texto(s, x + 0.3, 3.0, 3.35, 0.5, h_, size=22, color=VINO, bold=True)
    texto(s, x + 0.3, 3.6, 3.35, 1.8, d_, size=16, color=TINTA)
caja(s, 0.6, 5.85, 12.1, 0.85, fill=VINO)
texto(s, 0.8, 5.9, 11.7, 0.75, "La decisión que estudio: planeación mensual de recursos por localidad. El dato llega hasta localidad y mes; no trae cuadrante ni coordenadas.",
      size=15, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
pie(s, 2)
nota2 = ("(Tiempo: 1,5 minutos.) El proyecto tiene tres preguntas encadenadas. Primera: pronosticar, pero con su margen de error, porque un número sin margen no sirve para decidir. "
         "Segunda: decidir. Si cada mes hay un presupuesto fijo para repartir entre localidades, ¿qué política de reparto funciona mejor cuando el pronóstico falla? "
         "Tercera: auditar el dato. Todo el análisis supone que el hurto registrado es una buena señal de la demanda; quise comprobar cuánto puedo creerle. "
         "Un límite importante: el dato llega solo hasta localidad y mes, así que no puedo hablar de rutas de patrullaje ni de cuadrantes; lo que decido es planeación mensual por localidad.")
notas(s, nota2)
registrar(2, "Tres preguntas, no una", "1,5 min", ["Pronosticar", "Decidir", "Auditar el dato", "Límite: localidad × mes"], nota2)

# 3. Dato
s = nueva(); titulo(s, "El dato", "Hurto a personas registrado: 19 localidades, 104 meses")
stats = [("19", "localidades"), ("104", "meses (2018-01 a 2026-08)"), ("39", "orígenes de evaluación (2023-01 a 2026-03)")]
for i, (v, l) in enumerate(stats):
    y = 1.75 + i * 1.5
    caja(s, 0.6, y, 3.3, 1.35, fill=GRIS_SUAVE)
    texto(s, 0.75, y + 0.05, 3.0, 0.75, v, size=40, color=ROSA, bold=True)
    texto(s, 0.75, y + 0.8, 3.0, 0.5, l, size=13, color=GRIS_TXT)
caja(s, 4.2, 1.65, 8.55, 4.2, fill=BLANCO, line=GRIS_BORDE)
imagen(s, "fig01_serie_historica.png", 4.3, 1.72, 8.35, 4.06, "Serie mensual del hurto a personas registrado con el confinamiento de 2020 y la falla de registro de noviembre y diciembre de 2025")
caja(s, 4.2, 6.0, 8.55, 0.75, fill=VINO)
texto(s, 4.35, 6.0, 8.25, 0.75, "Es registro, no delito: si se denuncia menos o el sistema falla, el número baja aunque el delito no.",
      size=14, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
pie(s, 3)
nota3 = ("(Tiempo: 2 minutos.) Los datos son del hurto a personas registrado por la Secretaría de Seguridad: 19 localidades, 104 meses, de enero de 2018 a agosto de 2026. "
         "Descarté los dos últimos meses publicados porque llegan incompletos. En la gráfica se ven dos caídas fuertes. La primera es el confinamiento de 2020, que tiene explicación. "
         "La segunda, noviembre y diciembre de 2025, es una falla de registro cuya causa no conozco; las reemplacé con el promedio de los tres meses anteriores usando solo información disponible en ese momento, y no las usé para evaluar. "
         "Lo que más quiero que se lleven de esta diapositiva es la frase de abajo: esto es lo que se registró, no lo que pasó.")
notas(s, nota3)
registrar(3, "Hurto a personas registrado: 19 localidades, 104 meses", "2 min",
          ["19 localidades · 104 meses · 39 orígenes de evaluación", "Gráfica de la serie con las dos caídas", "Es registro, no delito"], nota3)

# 4. Método
s = nueva(); titulo(s, "Cómo lo evalué", "Reglas fijadas antes de ver los resultados")
pasos = [("Plan antes de resultados", "Métrica, política de referencia y reglas escritas en un documento antes de correr (fases 2 a 6)."),
         ("Baseline primero", "Una media móvil de 3 meses es la vara: todo modelo debe superarla."),
         ("Origen móvil", "Simulo estar en un mes pasado, predigo 6 meses, avanzo y repito. Nunca se mira el futuro."),
         ("Cobertura verificada", "Un intervalo del 80 % solo vale si el 80 % de las veces contiene el valor real.")]
for i, (h_, d_) in enumerate(pasos):
    x = 0.6 + i * 3.05
    caja(s, x, 1.85, 2.9, 3.9, fill=GRIS_SUAVE)
    circulo_num(s, x + 0.25, 2.1, 0.55, i + 1, size=16)
    texto(s, x + 0.2, 2.85, 2.55, 0.9, h_, size=17, color=VINO, bold=True)
    texto(s, x + 0.2, 3.75, 2.55, 1.9, d_, size=14, color=TINTA)
caja(s, 0.6, 6.0, 12.1, 0.7, fill=VINO)
texto(s, 0.8, 6.0, 11.7, 0.7, "Cada fase fue revisada por un agente independiente del que escribió el código, y los errores que encontró se corrigieron.",
      size=14, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
pie(s, 4)
nota4 = ("(Tiempo: 1,5 minutos.) Cuatro reglas guían todo el trabajo. Una: escribí el plan de cada fase antes de ver resultados, para no ajustar la regla al resultado. "
         "Dos: empiezo siempre por un baseline simple, la media móvil de tres meses, y exijo que cualquier modelo lo supere. "
         "Tres: la evaluación es de origen móvil. Me ubico en un mes del pasado, hago el pronóstico, avanzo un mes y repito 39 veces, sin dejar nunca que el futuro se cuele en el pasado. "
         "Cuatro: no supongo que los intervalos de incertidumbre son correctos; mido cuántas veces contienen el valor real. "
         "Además usé un agente independiente para revisar cada fase, y encontró errores reales que corregí; lo cuento porque forma parte de cómo trabajé.")
notas(s, nota4)
registrar(4, "Reglas fijadas antes de ver los resultados", "1,5 min", [p[0] for p in pasos], nota4)

# 5-9. Fases con figura
slide_figura(5, "Fase 1 · Pronóstico", "¿Un modelo sofisticado supera a la media móvil?", "fig02_modelos_wape.png",
             "Error porcentual ponderado por modelo; la media móvil de 3 meses tiene el menor error",
             ["Media móvil de 3 meses: error de 18,0 %.", "LightGBM: 19,3 %.", "La ventaja sobre el naive no se distingue del ruido."],
             "No la superó. Es un resultado negativo y lo reporto tal cual.",
             "2 min",
             "(Tiempo: 2 minutos.) Probé varios modelos contra la media móvil de tres meses, que es simplemente predecir el promedio de los últimos tres meses. "
             "El error de la media móvil fue de 18,0 %, y el del LightGBM, un modelo de aprendizaje automático muy usado, 19,3 %. Es decir: el modelo sofisticado no la superó. "
             "Además, la media móvil tampoco se distingue claramente del naive, que es repetir el mes anterior. Podría haber buscado variables hasta que algo ganara; "
             "preferí reportar el resultado negativo, porque es información útil: con este dato, la vara es difícil de superar.")
slide_figura(6, "Fase 2 · Incertidumbre", "¿Los intervalos dicen la verdad?", "fig03_cobertura_intervalos.png",
             "Cobertura del intervalo 80 % por método con su intervalo de confianza",
             ["LightGBM sin corregir: cubre 58,3 % cuando promete 80 %.", "Con conformal: 75,8 %. Media móvil con conformal: 78,2 % [70,5; 84,8].", "En 2023 la cobertura cayó a 69 %."],
             "La calibración funciona en promedio; no garantiza cada año.",
             "2,5 min",
             "(Tiempo: 2,5 minutos.) Un pronóstico útil dice entre A y B con 80 por ciento de confianza. Revisé si eso era cierto. "
             "Los intervalos del LightGBM, tal como salen, contienen el valor real solo 58,3 por ciento de las veces. Con conformal prediction, una técnica que ajusta el rango según los errores recientes, sube a 75,8. "
             "La media móvil con el mismo ajuste llega a 78,2, con un intervalo de confianza de 70,5 a 84,8, así que es compatible con el 80. "
             "Pero hay una salvedad que no escondo: en 2023 esa cobertura cayó a 69 por ciento. Una cifra global puede ocultar un año malo. Por eso en el repositorio reporto la cobertura por año.")
slide_figura(7, "Fase 3 · Decisión", "De pronosticar a decidir", "fig05_asignacion.png",
             "Exceso de faltante por política de asignación para horizontes de 1 y 3 meses",
             ["Reparto parejo: 19,9 % de exceso de faltante.", "Reparto informado (mes anterior, media móvil, LightGBM): 2,7 % a 3,2 % a un mes.", "La política que usa la incertidumbre fue igual o marginalmente peor."],
             "Importa más cómo se reparte que qué modelo pronostica.",
             "2,5 min",
             "(Tiempo: 2,5 minutos.) Aquí paso de pronosticar a decidir. Con un presupuesto fijo, comparé políticas de reparto. "
             "La métrica es el exceso de faltante: la parte de la demanda que quedó sin atender y que se pudo evitar repartiendo mejor. Repartir parejo deja casi 20 por ciento. "
             "Repartir según el mes anterior, la media móvil o el LightGBM lo baja a entre 2,7 y 3,2 por ciento a un mes. "
             "Y aquí está el resultado que más me sorprendió: una política que usa la incertidumbre de la Fase 2 no mejoró; fue igual o marginalmente peor. "
             "La lección es que cómo se reparte importa más que qué modelo pronostica. Aclaro que esto mide pérdida de planeación, no delito evitado.")
slide_figura(8, "Fase 4 · Sesgo de registro", "¿Me engaña el dato?", "fig06_subregistro_retroalimentacion.png",
             "Ejercicio hipotético: exceso de faltante según la dispersión del subregistro y amplificación por retroalimentación",
             ["Las cifras recientes se revisan: junio −10,5 % y agosto +9,0 % entre dos versiones del archivo.", "Subregistro: ejercicio hipotético, no una medición.", "Con σ = 0,2 el exceso pasa de 3,0 % a 6,6 %."],
             "Si el registro es desigual, repartir según él puede reforzar la desigualdad.",
             "2,5 min",
             "(Tiempo: 2,5 minutos.) Si en unas localidades se denuncia menos que en otras, repartir según el registro puede dejar sin recursos a quien más los necesita, y eso puede reforzarse con el tiempo. "
             "Lo que sí pude medir: los meses recientes se corrigen después de publicados; entre dos versiones del archivo, junio cambió menos 10,5 por ciento y agosto más 9. "
             "Lo que no pude medir es cuánto se subregistra. Lo hice como ejercicio hipotético: si el registro variara entre localidades con una dispersión de 0,2, el exceso de faltante pasaría de 3,0 a 6,6 por ciento. "
             "Subrayo: esos parámetros son un escenario, no una estimación. Su valor es mostrar que el supuesto registrado igual a demanda es el eslabón más débil del proyecto.")
slide_figura(9, "Fase 5 · Efecto causal", "¿Qué efecto tuvo el confinamiento de 2020?", "fig07_efecto_confinamiento.png",
             "Efecto estimado del confinamiento frente al contrafactual y banda de ruido del placebo de 2019",
             ["Abril de 2020: −77 % frente al contrafactual.", "Diciembre: alrededor de −40 %.", "Placebo en 2019: el efecto falso nunca pasó de ±12,3 %."],
             "Es un contrafactual con supuestos, no un experimento: no hay grupo sin tratar.",
             "2,5 min",
             "(Tiempo: 2,5 minutos.) Quise estimar cuánto cayó el hurto registrado por el confinamiento. Como todas las localidades fueron afectadas a la vez, no puedo usar control sintético ni diferencias en diferencias, que necesitan un grupo sin tratar. "
             "Construí un contrafactual: el mismo mes de 2019 ajustado por el crecimiento de enero y febrero de 2020. Para saber cuánto de esa diferencia es ruido, apliqué el mismo método a 2019, en un año sin un choque de esa escala, aunque hubo un paro nacional en noviembre; el efecto falso nunca pasó de 12,3 por ciento. "
             "En abril de 2020 el efecto fue de menos 77 por ciento, muy por fuera de esa banda, y en diciembre seguía en torno a menos 40. "
             "Es una estimación con supuestos que no puedo verificar, no un experimento.")

# 10. Servicio y monitor
s = nueva(); titulo(s, "Fase 6 · Ingeniería", "Dejarlo funcionando y vigilado")
stats = [("35", "pruebas automáticas"), ("7 de 7", "errores plantados, detectados"), ("CI", "verde en GitHub (Python 3.12)")]
for i, (v, l) in enumerate(stats):
    y = 1.75 + i * 1.5
    caja(s, 0.6, y, 3.3, 1.35, fill=GRIS_SUAVE)
    texto(s, 0.75, y + 0.05, 3.0, 0.75, v, size=36, color=ROSA, bold=True)
    texto(s, 0.75, y + 0.8, 3.0, 0.5, l, size=13, color=GRIS_TXT)
caja(s, 4.2, 1.65, 8.55, 4.2, fill=BLANCO, line=GRIS_BORDE)
imagen(s, "fig09_monitor.png", 4.3, 1.72, 8.35, 4.06, "Puntaje del monitor de deriva con las alarmas de marzo de 2020 y noviembre de 2025 y una alarma falsa")
caja(s, 4.2, 6.0, 8.55, 0.75, fill=VINO)
texto(s, 4.35, 6.0, 8.25, 0.75, "Es una demostración local, no un servicio en producción. En la vida real avisaría con al menos 2 meses de retraso.",
      size=14, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
pie(s, 10)
nota10 = ("(Tiempo: 2 minutos.) La última fase es ingeniería: un análisis que nadie puede volver a ejecutar no sirve. Hay una API local que recalcula el pronóstico desde el dato actualizado, "
          "35 pruebas automáticas, y un flujo de integración continua que ya corrió en GitHub y pasó. Para comprobar que las pruebas sirven, planté siete errores a propósito, como una fuga de información del futuro, y las pruebas detectaron los siete; el script está en el repositorio. "
          "El monitor de deriva, con una regla fijada antes de ver su resultado, marca marzo de 2020 y noviembre de 2025, con una falsa alarma en 64 meses. "
          "Con solo dos eventos conocidos no puedo estimar bien la tasa de falsas alarmas. Y subrayo: es una demostración local, sin despliegue ni autenticación.")
notas(s, nota10)
registrar(10, "Dejarlo funcionando y vigilado", "2 min", ["35 pruebas · 7 de 7 mutaciones · CI verde", "Monitor de deriva", "Demostración local"], nota10)

# 11. Afirmo / no afirmo
s = nueva(); titulo(s, "Conclusiones", "Lo que puedo afirmar y lo que no")
afirmo = ["Una media móvil de 3 meses es una vara difícil de superar con este dato.", "Cómo se reparte el recurso importa más que el modelo.",
          "Los intervalos hay que verificarlos: el 80 % global ocultó un año malo.", "El hurto registrado cayó muy fuerte en 2020 y falló en nov-dic 2025."]
no_afirmo = ["Que el registro sea el delito.", "Que reforzar una localidad baje el delito.", "La causa de la falla de nov-dic 2025.",
             "Por qué el golpe de 2020 varió por localidad.", "La tasa real de falsas alarmas del monitor."]
caja(s, 0.6, 1.7, 5.95, 0.55, fill=VINO, redondeada=False)
texto(s, 0.75, 1.7, 5.7, 0.55, "Puedo afirmar", size=18, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
caja(s, 6.75, 1.7, 5.95, 0.55, fill=GRIS_TXT, redondeada=False)
texto(s, 6.9, 1.7, 5.7, 0.55, "No puedo afirmar", size=18, color=BLANCO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
caja(s, 0.6, 2.25, 5.95, 4.5, fill=GRIS_SUAVE, redondeada=False)
caja(s, 6.75, 2.25, 5.95, 4.5, fill=GRIS_SUAVE, redondeada=False)
texto(s, 0.8, 2.45, 5.6, 4.2, afirmo, size=16, vinetas=True, espacio=12)
texto(s, 6.95, 2.45, 5.6, 4.2, no_afirmo, size=16, vinetas=True, espacio=12)
pie(s, 11)
nota11 = ("(Tiempo: 2 minutos.) Si me quedo con una sola diapositiva de conclusiones, es esta. Puedo afirmar cuatro cosas: la media móvil de tres meses es una vara difícil de superar con este dato; "
          "cómo se reparte el recurso importa más que el modelo que pronostica; los intervalos de incertidumbre hay que verificarlos, porque el 80 por ciento global ocultó un año malo; y el hurto registrado cayó muy fuerte en 2020 y falló en noviembre y diciembre de 2025. "
          "Y hay cinco cosas que no puedo afirmar: que el registro sea el delito, que reforzar una localidad baje el delito, la causa de la falla de fin de 2025, por qué el golpe de 2020 varió por localidad, y la tasa real de falsas alarmas del monitor. "
          "Decir lo que no sé es parte del resultado, no una debilidad.")
notas(s, nota11)
registrar(11, "Lo que puedo afirmar y lo que no", "2 min", afirmo + ["—"] + no_afirmo, nota11)

# 12. Recomendaciones
s = nueva(); titulo(s, "Qué recomendaría", "Cuatro pasos para usar esto con criterio")
recs = [("Usar la media móvil de 3 meses con intervalos conformales como línea base", "y reportar la cobertura por año, no solo la global."),
        ("No invertir en modelos más complejos sin una variable nueva:", "por ejemplo, datos por cuadrante, que esta fuente no trae."),
        ("Medir el subregistro con una fuente independiente", "como encuestas de victimización, antes de usar el registro como demanda."),
        ("Dejar el monitor corriendo cada mes", "y tratar una alarma como \"revisar el dato\", no como \"el delito cambió\".")]
for i, (a, b) in enumerate(recs):
    y = 1.7 + i * 1.25
    caja(s, 0.6, y, 12.1, 1.1, fill=GRIS_SUAVE)
    circulo_num(s, 0.85, y + 0.22, 0.65, i + 1, size=20)
    texto(s, 1.8, y + 0.1, 10.7, 0.9, [[(a + " ", {"bold": True, "color": VINO}), (b, {})]], size=17, anchor=MSO_ANCHOR.MIDDLE)
pie(s, 12)
nota12 = ("(Tiempo: 1,5 minutos.) Si esto fuera a usarse, recomendaría cuatro cosas. Primera: usar como línea base la media móvil con intervalos conformales y reportar siempre la cobertura por año. "
          "Segunda: no invertir en modelos más complejos mientras no haya una variable nueva, por ejemplo datos a nivel de cuadrante, que esta fuente no trae. "
          "Tercera: medir el subregistro con una fuente independiente, como encuestas de victimización, antes de usar el registro como si fuera demanda. "
          "Cuarta: dejar el monitor corriendo cada mes y leer una alarma como una invitación a revisar el dato, no como una prueba de que el delito cambió.")
notas(s, nota12)
registrar(12, "Cuatro pasos para usar esto con criterio", "1,5 min", [r[0] + " " + r[1] for r in recs], nota12)

# 13. Preguntas
s = nueva(); titulo(s, "Preguntas probables", "Lo que me pueden preguntar")
qa = [("¿Por qué una media móvil y no un modelo mejor?", "Porque ninguno la superó fuera del ruido; reporté el resultado."),
      ("¿Por qué no control sintético o diferencias en diferencias?", "Todas las localidades fueron afectadas a la vez: no hay unidad sin tratar."),
      ("¿Por qué mostrar que 2023 falló?", "Porque una cifra global puede ocultar un año malo; decidir con ella sin saberlo es el riesgo."),
      ("¿Qué haría con más datos?", "Datos por cuadrante y una medida independiente de subregistro.")]
for i, (q, a) in enumerate(qa):
    y = 1.7 + i * 1.25
    caja(s, 0.6, y, 12.1, 1.1, fill=GRIS_SUAVE)
    texto(s, 0.85, y + 0.08, 11.6, 0.45, q, size=16, color=VINO, bold=True)
    texto(s, 0.85, y + 0.55, 11.6, 0.5, a, size=15, color=TINTA)
pie(s, 13)
nota13 = ("(Tiempo: 1 minuto, o más si hay preguntas.) Estas son las cuatro preguntas que me parecen más probables. "
          "Por qué la media móvil: porque ningún modelo la superó fuera del ruido y preferí reportarlo. "
          "Por qué no control sintético ni diferencias en diferencias: porque todas las localidades fueron afectadas a la vez y esos métodos necesitan una unidad sin tratar. "
          "Por qué mostrar que 2023 falló: porque una cifra global puede esconder un año malo, y el riesgo es decidir con ella sin saberlo. "
          "Y con más datos: información por cuadrante y una medida independiente del subregistro. Si me preguntan algo que no sé, lo digo, y señalo qué datos haría falta tener.")
notas(s, nota13)
registrar(13, "Lo que me pueden preguntar", "1 min + preguntas", [f"{q} → {a}" for q, a in qa], nota13)

# 14. Cierre
s = prs.slides.add_slide(BLANK); fondo(s, VINO)
texto(s, 0.7, 1.5, 11, 0.9, "Gracias", size=44, color=BLANCO, bold=True)
texto(s, 0.7, 2.7, 11.5, 1.2, "Todo se reproduce con un comando: python scripts/run_all.py", size=20, color="F3DCE5")
caja(s, 0.7, 4.0, 8.6, 1.9, fill=ROSA_OSC)
texto(s, 0.95, 4.1, 8.2, 1.7, [[("Repositorio  ", {"bold": True}), (REPO, {})],
                               [("Guía en lenguaje natural, informes en PDF y notebooks dentro del repositorio", {})],
                               [(AUTOR, {"bold": True})]], size=15, color=BLANCO, anchor=MSO_ANCHOR.MIDDLE)
texto(s, 0.7, 6.55, 12, 0.5, "Proyecto independiente de portafolio; no es un producto oficial de la SDSCJ. Datos: SDSCJ/SIEDCO.", size=11, color="D9B5C2")
nota14 = ("(Tiempo: 30 segundos.) Gracias. Todo lo que mostré se puede reproducir con un comando, y en el repositorio están los informes por fase, "
          "una guía en lenguaje natural, los notebooks y la ficha del modelo. Con gusto recibo preguntas y críticas, en particular sobre los supuestos del subregistro y del contrafactual, que son lo más discutible del proyecto.")
notas(s, nota14)
registrar(14, "Gracias", "0,5 min", ["Repositorio y reproducción en un comando"], nota14)

prs.core_properties.title = "Seguridad en Bogotá: del pronóstico a la decisión (presentación de resultados)"
prs.core_properties.author = AUTOR
prs.save(OUT / "presentacion_resultados.pptx")

# ---- guion en markdown -----------------------------------------------------------------------------------------
L = ["# Guion de la presentación de resultados", "",
     f"**Autor:** {AUTOR} · Duración sugerida: unos 22 minutos más preguntas · Archivo: `presentacion_resultados.pptx` (las notas del orador están dentro del archivo y repetidas aquí).", "",
     "Colores: paleta pública de scj.gov.co (rosa #D13064, vino #5C182E, gris #575756, azul GOV.CO #3366CC). Sin logo; proyecto independiente, no oficial.", ""]
for n, t, tiempo, pant, nota in GUION:
    L += [f"## Diapositiva {n} · {t}", f"*Tiempo: {tiempo}*", "", "**En pantalla**", ""] + [f"- {p}" for p in pant] + ["", "**Qué decir**", "", nota, ""]
(OUT / "guion_presentacion.md").write_text("\n".join(L), encoding="utf-8")
print("ok", OUT / "presentacion_resultados.pptx", len(GUION), "diapositivas")
