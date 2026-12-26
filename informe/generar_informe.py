"""
Genera el informe de la Actividad #6 (Desarrollo de Aplicaciones Web)
en formato APA 7 (.docx) y luego se convierte a PDF con LibreOffice.
"""

import os
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(BASE)
EVIDENCIA = os.path.join(RAIZ, "evidencias", "pruebas_api.txt")
SALIDA_DOCX = os.path.join(BASE, "Informe_Actividad6_DAW_Panezo_Borys.docx")

REPO_URL = "https://github.com/Eleryusaki01/actividad6-microservicios-daw"
LOGO_UTM = os.path.join(RAIZ, "evidencias", "logo_utm.png")
DIAGRAMA = os.path.join(RAIZ, "evidencias", "diagrama_arquitectura.png")

# Paleta de colores tomada del escudo de la UTM (Patria, Tecnica, Cultura)
AZUL = RGBColor(0x00, 0x90, 0xD0)
VERDE = RGBColor(0x10, 0x90, 0x40)
AMARILLO = RGBColor(0xF2, 0xC8, 0x1A)
ROJO = RGBColor(0xD0, 0x20, 0x20)
AZUL_HEX = "0090D0"
VERDE_HEX = "109040"

doc = Document()


def fondo_celda(celda, color_hex):
    """Aplica un color de fondo (sombreado) a una celda de tabla."""
    propiedades = celda._tc.get_or_add_tcPr()
    sombreado = OxmlElement("w:shd")
    sombreado.set(qn("w:val"), "clear")
    sombreado.set(qn("w:color"), "auto")
    sombreado.set(qn("w:fill"), color_hex)
    propiedades.append(sombreado)

# ------------------------------------------------------------------ #
# Configuracion de pagina: margenes 2.54 cm y fuente Times New Roman 12
# ------------------------------------------------------------------ #
seccion = doc.sections[0]
seccion.top_margin = Cm(2.54)
seccion.bottom_margin = Cm(2.54)
seccion.left_margin = Cm(2.54)
seccion.right_margin = Cm(2.54)

estilo_normal = doc.styles["Normal"]
estilo_normal.font.name = "Times New Roman"
estilo_normal.font.size = Pt(12)
estilo_normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
estilo_normal.paragraph_format.line_spacing = 2.0


def agregar_numero_pagina(parrafo):
    """Inserta el campo PAGE (numero de pagina) en el encabezado."""
    run = parrafo.add_run()
    fld_ini = OxmlElement("w:fldChar")
    fld_ini.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_fin = OxmlElement("w:fldChar")
    fld_fin.set(qn("w:fldCharType"), "end")
    run._r.append(fld_ini)
    run._r.append(instr)
    run._r.append(fld_fin)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)


# Numero de pagina arriba a la derecha (APA 7)
encabezado = seccion.header.paragraphs[0]
encabezado.alignment = WD_ALIGN_PARAGRAPH.RIGHT
agregar_numero_pagina(encabezado)


def p(texto="", negrita=False, centrado=False, cursiva=False, espacio=2.0,
      tam=12, sangria=0.0, color=None):
    """Agrega un parrafo con el formato APA indicado."""
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing = espacio
    par.paragraph_format.space_after = Pt(0)
    if centrado:
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sangria:
        par.paragraph_format.first_line_indent = Cm(sangria)
    run = par.add_run(texto)
    run.bold = negrita
    run.italic = cursiva
    run.font.size = Pt(tam)
    run.font.name = "Times New Roman"
    if color is not None:
        run.font.color.rgb = color
    return par


def titulo_nivel(texto, nivel=1):
    """Titulo APA: nivel 1 centrado y negrita; nivel 2 alineado a la izquierda.
    Se usa la paleta del escudo de la UTM para dar color a los titulos."""
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing = 2.0
    par.paragraph_format.space_before = Pt(12)
    par.paragraph_format.space_after = Pt(0)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER if nivel == 1 else WD_ALIGN_PARAGRAPH.LEFT
    run = par.add_run(texto)
    run.bold = True
    run.font.size = Pt(12)
    run.font.name = "Times New Roman"
    run.font.color.rgb = AZUL if nivel == 1 else VERDE
    return par


def anadir_hipervinculo(parrafo, url, texto, tam_pt=8):
    """Inserta un hipervínculo (clickable) en un párrafo de Word."""
    part = parrafo.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    enlace = OxmlElement("w:hyperlink")
    enlace.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), "Times New Roman")
    rfonts.set(qn("w:hAnsi"), "Times New Roman")
    rpr.append(rfonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rpr.append(color)
    sub = OxmlElement("w:u")
    sub.set(qn("w:val"), "single")
    rpr.append(sub)
    tam = OxmlElement("w:sz")
    tam.set(qn("w:val"), str(int(tam_pt * 2)))
    rpr.append(tam)
    run.append(rpr)
    txt = OxmlElement("w:t")
    txt.text = texto
    run.append(txt)
    enlace.append(run)
    parrafo._p.append(enlace)


def p_con_enlaces(texto, negrita=False, centrado=False, cursiva=False, espacio=2.0,
                  tam=12, sangria=0.0, sangria_francesa=0.0, color=None):
    """Agrega un párrafo convirtiendo automáticamente las URLs en enlaces clicables."""
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing = espacio
    par.paragraph_format.space_after = Pt(0)
    if centrado:
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if sangria:
        par.paragraph_format.first_line_indent = Cm(sangria)
    if sangria_francesa:
        par.paragraph_format.left_indent = Cm(sangria_francesa)
        par.paragraph_format.first_line_indent = Cm(-sangria_francesa)
    for parte in re.split(r"(https?://\S+)", texto):
        if not parte:
            continue
        if re.match(r"https?://", parte):
            anadir_hipervinculo(par, parte, parte, tam_pt=tam)
        else:
            run = par.add_run(parte)
            run.bold = negrita
            run.italic = cursiva
            run.font.size = Pt(tam)
            run.font.name = "Times New Roman"
            if color is not None:
                run.font.color.rgb = color
    return par


def mono(texto, tam=8, espacio=1.0):
    """Parrafo monoespaciado (para diagramas y salida de consola)."""
    par = doc.add_paragraph()
    par.paragraph_format.line_spacing = espacio
    par.paragraph_format.space_after = Pt(0)
    run = par.add_run(texto)
    run.font.name = "Courier New"
    run.font.size = Pt(tam)
    return par


def tabla(encabezados, filas, anchos=None, tam=10):
    """Crea una tabla con encabezado en negrita y bordes simples."""
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(encabezados):
        hdr[i].text = ""
        par = hdr[i].paragraphs[0]
        par.paragraph_format.line_spacing = 1.0
        run = par.add_run(h)
        run.bold = True
        run.font.size = Pt(tam)
        run.font.name = "Times New Roman"
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        fondo_celda(hdr[i], AZUL_HEX)
    for fila in filas:
        celdas = t.add_row().cells
        for i, val in enumerate(fila):
            celdas[i].text = ""
            par = celdas[i].paragraphs[0]
            par.paragraph_format.line_spacing = 1.0
            run = par.add_run(str(val))
            run.font.size = Pt(tam)
            run.font.name = "Times New Roman"
    if anchos:
        for fila in t.rows:
            for i, w in enumerate(anchos):
                fila.cells[i].width = Cm(w)
    return t


# ================================================================== #
# PORTADA
# ================================================================== #
# Logo de la Universidad Tecnica de Manabi en la parte superior
par_logo = doc.add_paragraph()
par_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
par_logo.paragraph_format.space_after = Pt(6)
par_logo.add_run().add_picture(LOGO_UTM, width=Cm(3.2))

p("UNIVERSIDAD TÉCNICA DE MANABÍ", negrita=True, centrado=True, color=AZUL)
p("Facultad de Ciencias Informáticas", centrado=True)
p("Carrera: Tecnologías de la Información", centrado=True)
p("Modalidad en línea", centrado=True)
p("")
p("Desarrollo de Aplicaciones Web", negrita=True, centrado=True, color=VERDE)
p("Docente: Manuel Geovanny Bravo Pico", centrado=True)
p("")
p("Actividad #6", negrita=True, centrado=True, color=ROJO)
p("Aplicación Web con Arquitectura de Microservicios", negrita=True, centrado=True)
p("Unidad 3", centrado=True)
p("")
p("Estudiante: Borys Alexy Panezo Guerrero", centrado=True)
p("Cédula: 1313420133", centrado=True)
p("Correo: b.panezo0133@utm.edu.ec", centrado=True)
p("Grupo Moodle: APP_F", centrado=True)
p("")
p("Diciembre de 2026", centrado=True)

doc.add_page_break()

# ================================================================== #
# 1. INTRODUCCIÓN Y OBJETIVO
# ================================================================== #
titulo_nivel("Actividad #6: Aplicación Web con Arquitectura de Microservicios", 1)

p("La presente actividad consiste en el diseño e implementación de una aplicación web "
  "de gestión de una biblioteca utilizando una arquitectura de microservicios. Se "
  "aplicaron los principios de separación de responsabilidades, comunicación entre "
  "servicios y desarrollo de APIs REST. Cada servicio mantiene su propia base de datos "
  "independiente y el frontend web consume todas las APIs para realizar las operaciones.",
  sangria=1.27, espacio=2.0)

titulo_nivel("Objetivo", 2)
p("Desarrollar una aplicación web basada en microservicios que permita gestionar "
  "información de manera distribuida mediante servicios independientes y comunicados a "
  "través de APIs REST, validando la integridad de las operaciones entre servicios.",
  sangria=1.27, espacio=2.0)

# ================================================================== #
# 2. ARQUITECTURA
# ================================================================== #
titulo_nivel("Arquitectura de Microservicios", 1)
p("La solución se compone de tres microservicios independientes (Usuarios, Libros y "
  "Préstamos), cada uno implementado con Python y el framework Flask, con su propia base "
  "de datos SQLite, y un frontend web en HTML y JavaScript que consume las APIs REST. El "
  "microservicio de Préstamos se comunica con los servicios de Usuarios y Libros mediante "
  "peticiones HTTP para validar la información antes de registrar un préstamo.",
  sangria=1.27, espacio=2.0)

doc.add_page_break()
titulo_nivel("Diagrama de la arquitectura", 2)
p("Figura 1", negrita=True)
p("Diagrama de la arquitectura de microservicios de la biblioteca", cursiva=True)
par_fig = doc.add_paragraph()
par_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
par_fig.paragraph_format.space_after = Pt(6)
par_fig.add_run().add_picture(DIAGRAMA, width=Cm(15.5))
p("")

titulo_nivel("Microservicio de Usuarios", 2)
p("Implementado en usuarios/app.py (puerto 5001), con la base de datos usuarios.db. "
  "Gestiona el registro y la consulta de usuarios.", sangria=1.27, espacio=2.0)
p("Tabla 1", negrita=True)
p("Estructura de la tabla usuarios", cursiva=True)
tabla(
    ["Campo", "Tipo", "Descripción"],
    [
        ["id", "INTEGER PK", "Identificador único autoincremental"],
        ["nombre", "TEXT NOT NULL", "Nombre completo del usuario"],
        ["email", "TEXT UNIQUE", "Correo electrónico (único)"],
        ["cedula", "TEXT", "Cédula del usuario"],
        ["creado_en", "TEXT", "Fecha de registro (ISO 8601)"],
    ],
    anchos=[4, 4, 8], tam=10,
)
p("")

titulo_nivel("Microservicio de Libros", 2)
p("Implementado en libros/app.py (puerto 5002), con la base de datos libros.db. Gestiona "
  "el registro de libros y la consulta de libros disponibles.", sangria=1.27, espacio=2.0)
p("Tabla 2", negrita=True)
p("Estructura de la tabla libros", cursiva=True)
tabla(
    ["Campo", "Tipo", "Descripción"],
    [
        ["id", "INTEGER PK", "Identificador único autoincremental"],
        ["titulo", "TEXT NOT NULL", "Título del libro"],
        ["autor", "TEXT NOT NULL", "Autor del libro"],
        ["isbn", "TEXT UNIQUE", "Código ISBN (único)"],
        ["disponible", "INTEGER (0/1)", "1 = disponible, 0 = prestado"],
        ["creado_en", "TEXT", "Fecha de registro (ISO 8601)"],
    ],
    anchos=[4, 4, 8], tam=10,
)
p("")

titulo_nivel("Microservicio de Préstamos", 2)
p("Implementado en prestamos/app.py (puerto 5003), con la base de datos prestamos.db. "
  "Registra préstamos, consulta el historial y orquesta la comunicación con los otros dos "
  "servicios.", sangria=1.27, espacio=2.0)
p("Tabla 3", negrita=True)
p("Estructura de la tabla prestamos", cursiva=True)
tabla(
    ["Campo", "Tipo", "Descripción"],
    [
        ["id", "INTEGER PK", "Identificador único autoincremental"],
        ["usuario_id", "INTEGER", "ID del usuario (referencia lógica a Usuarios)"],
        ["libro_id", "INTEGER", "ID del libro (referencia lógica a Libros)"],
        ["fecha_prestamo", "TEXT", "Fecha y hora del préstamo"],
        ["fecha_devolucion", "TEXT", "Fecha y hora de devolución (nullable)"],
        ["estado", "TEXT", "'activo' o 'devuelto'"],
    ],
    anchos=[4, 4, 8], tam=10,
)
p("")

# ================================================================== #
# 3. COMUNICACIÓN ENTRE SERVICIOS
# ================================================================== #
titulo_nivel("Comunicación entre Servicios", 1)
p("La comunicación entre servicios se realiza mediante peticiones HTTP. El microservicio "
  "de Préstamos, antes de registrar un préstamo, ejecuta el siguiente flujo:",
  sangria=1.27, espacio=2.0)
p("1) Valida que el usuario exista consultando GET /api/usuarios/<id> al servicio de "
  "Usuarios. Si no existe, responde con código 400.", sangria=1.27, espacio=2.0)
p("2) Valida que el libro exista y esté disponible consultando GET /api/libros/<id> al "
  "servicio de Libros. Si no está disponible, responde con código 400.",
  sangria=1.27, espacio=2.0)
p("3) Reserva el libro mediante PUT /api/libros/<id>/disponibilidad con "
  "{\"disponible\": false}.", sangria=1.27, espacio=2.0)
p("4) Registra el préstamo en su propia base de datos y devuelve el préstamo enriquecido "
  "con los datos del usuario y del libro.", sangria=1.27, espacio=2.0)
p("Al devolver un préstamo (PUT /api/prestamos/<id>/devolver), el servicio marca el "
  "préstamo como 'devuelto' y vuelve a poner el libro como disponible.", sangria=1.27,
  espacio=2.0)

# ================================================================== #
# 4. ENDPOINTS
# ================================================================== #
titulo_nivel("APIs REST implementadas", 1)
p("Tabla 4", negrita=True)
p("Endpoints de los tres microservicios", cursiva=True)
tabla(
    ["Método", "Endpoint", "Descripción"],
    [
        ["GET", "/api/usuarios", "Lista todos los usuarios"],
        ["GET", "/api/usuarios/<id>", "Devuelve un usuario por id"],
        ["POST", "/api/usuarios", "Registra un usuario"],
        ["GET", "/api/libros", "Lista todos los libros"],
        ["GET", "/api/libros/disponibles", "Lista libros disponibles"],
        ["GET", "/api/libros/<id>", "Devuelve un libro por id"],
        ["POST", "/api/libros", "Registra un libro"],
        ["PUT", "/api/libros/<id>/disponibilidad", "Cambia disponibilidad de un libro"],
        ["GET", "/api/prestamos", "Historial de préstamos"],
        ["POST", "/api/prestamos", "Registra un préstamo (valida Usuarios y Libros)"],
        ["PUT", "/api/prestamos/<id>/devolver", "Devuelve un libro y libera el ejemplar"],
    ],
    anchos=[2, 6.5, 7.5], tam=9,
)
p("")

# ================================================================== #
# 5. FRONTEND
# ================================================================== #
titulo_nivel("Frontend Web", 1)
p("El frontend se implementó en el archivo frontend/index.html con HTML5, CSS y "
  "JavaScript puro (fetch). Permite registrar usuarios, registrar libros, registrar "
  "préstamos, consultar las listas y devolver libros. Consume directamente las APIs REST "
  "de los tres microservicios en los puertos 5001, 5002 y 5003, y se sirve en el puerto "
  "8080. Todo el código (backend y frontend) está comentado.", sangria=1.27, espacio=2.0)

# ================================================================== #
# 6. PRUEBAS
# ================================================================== #
titulo_nivel("Pruebas Funcionales", 1)
p("Se ejecutaron pruebas a las APIs con curl para verificar el correcto funcionamiento de "
  "cada microservicio y de la comunicación entre ellos. La Tabla 5 resume los casos "
  "probados.", sangria=1.27, espacio=2.0)
p("Tabla 5", negrita=True)
p("Casos de prueba y resultados obtenidos", cursiva=True)
tabla(
    ["#", "Caso de prueba", "Resultado esperado", "Estado"],
    [
        ["1", "Registrar usuario", "HTTP 201", "OK"],
        ["2", "Registrar segundo usuario", "HTTP 201", "OK"],
        ["3", "Email duplicado", "HTTP 409", "OK"],
        ["4", "Consultar usuarios", "Lista de 2 usuarios", "OK"],
        ["5", "Registrar libro 1", "HTTP 201", "OK"],
        ["6", "Registrar libro 2", "HTTP 201", "OK"],
        ["7", "Consultar libros disponibles", "Lista de 2 libros", "OK"],
        ["8", "Préstamo con usuario inexistente", "HTTP 400 (rechazado)", "OK"],
        ["9", "Préstamo con libro inexistente", "HTTP 400 (rechazado)", "OK"],
        ["10", "Préstamo válido", "HTTP 201 (registrado)", "OK"],
        ["11", "Historial de préstamos", "1 préstamo activo", "OK"],
        ["12", "Libros disponibles tras préstamo", "Solo libro 2 disponible", "OK"],
        ["13", "Préstamo de libro ya prestado", "HTTP 400 (rechazado)", "OK"],
        ["14", "Devolver préstamo", "HTTP 200 (devuelto)", "OK"],
        ["15", "Libros disponibles tras devolución", "Libros 1 y 2 disponibles", "OK"],
        ["16", "Historial actualizado", "Préstamo devuelto", "OK"],
    ],
    anchos=[0.8, 6, 5.2, 2], tam=9,
)
p("")

titulo_nivel("Evidencia de la ejecución de pruebas", 2)
p("A continuación se muestra la salida de consola de las pruebas ejecutadas:",
  sangria=1.27, espacio=2.0)
with open(EVIDENCIA, encoding="utf-8") as f:
    contenido = f.read()
mono(contenido, tam=7.5, espacio=1.0)

# ================================================================== #
# 7. TABLA DE APORTES
# ================================================================== #
doc.add_page_break()
titulo_nivel("Tabla de Aportes por Integrante", 1)
p("Tabla 6", negrita=True)
p("Distribución del trabajo realizado (trabajo individual)", cursiva=True)
tabla(
    ["Integrante", "Parte desarrollada"],
    [
        ["Borys Alexy Panezo Guerrero",
         "Diseño de la arquitectura de microservicios; desarrollo del microservicio de "
         "Usuarios; microservicio de Libros; microservicio de Préstamos con comunicación "
         "entre servicios; frontend web; pruebas funcionales; documentación e informe."],
    ],
    anchos=[5, 12], tam=10,
)
p("")

# ================================================================== #
# 8. REPOSITORIO GIT
# ================================================================== #
titulo_nivel("Enlace al Repositorio Git", 1)
p("El código fuente completo (microservicios, frontend, pruebas e informe) está "
  "disponible en el siguiente repositorio de GitHub:", sangria=1.27, espacio=2.0)
p_con_enlaces(REPO_URL, centrado=True, espacio=2.0)

# ================================================================== #
# 9. CONCLUSIONES
# ================================================================== #
titulo_nivel("Conclusiones", 1)
p("La implementación de la aplicación web con arquitectura de microservicios permitió "
  "aplicar la separación de responsabilidades, ya que cada servicio gestiona su propio "
  "dominio y su propia base de datos de forma independiente.", sangria=1.27, espacio=2.0)
p("La comunicación entre servicios mediante APIs REST garantizó la integridad de los "
  "datos: el microservicio de Préstamos validó la existencia del usuario y la "
  "disponibilidad del libro antes de registrar un préstamo, rechazando operaciones "
  "inválidas.", sangria=1.27, espacio=2.0)
p("El frontend web consumió exitosamente las tres APIs, permitiendo realizar todas las "
  "operaciones del sistema (registro y consulta de usuarios, libros y préstamos, además "
  "de la devolución de libros).", sangria=1.27, espacio=2.0)

# ================================================================== #
# 10. REFERENCIAS (en su propia hoja, con enlaces clicables)
# ================================================================== #
doc.add_page_break()
titulo_nivel("Referencias", 1)
for ref in [
    "Flask. (2024). Flask Documentation (3.x). Pallets Projects. https://flask.palletsprojects.com/",
    "Fielding, R. T. (2000). Architectural styles and the design of network-based software "
    "architectures [Tesis doctoral, University of California, Irvine]. "
    "https://www.ics.uci.edu/~fielding/pubs/dissertation/top.htm",
    "Newman, S. (2021). Building microservices: Designing fine-grained systems (2.ª ed.). "
    "O'Reilly Media.",
    "SQLite. (2024). SQLite documentation. https://www.sqlite.org/docs.html",
]:
    p_con_enlaces(ref, espacio=2.0, tam=12, sangria_francesa=1.27)

# ================================================================== #
# ANEXO A: ENLACES A LOS ARCHIVOS DE RESPALDO (Google Drive)
# ================================================================== #
doc.add_page_break()
titulo_nivel("Anexo A", 1)
p("Enlaces a los archivos que respaldan el desarrollo de la actividad",
  cursiva=True, centrado=True)
p("")
p("Todos los archivos están alojados en Google Drive con acceso público mediante "
  "enlace. La carpeta completa y cada archivo pueden consultarse en los siguientes "
  "enlaces:", sangria=1.27, espacio=2.0)
p("")

ENLACE_CARPETA = "https://drive.google.com/open?id=1ZzpWbGfdQUZ7jhxumCylF4yyhfRRyPZe"
ARCHIVOS_DRIVE = [
    ("Informe final (PDF)", "https://drive.google.com/open?id=11KTAAx63zBqW_5ET99bxvwX3DfnAeYol"),
    ("Informe editable (DOCX)", "https://drive.google.com/open?id=1raHhU7pQ0cdR6btm4RppUX21ielusFXQ"),
    ("Evidencia de pruebas de las APIs", "https://drive.google.com/open?id=1VRlN54v4eeOeTDyBWfeR4CEqezLskNy1"),
    ("Microservicio de Usuarios (usuarios/app.py)", "https://drive.google.com/open?id=1_nJ1wk26jSoti8Cpir-fNqtVJ3oyXEYe"),
    ("Microservicio de Libros (libros/app.py)", "https://drive.google.com/open?id=1jQMdtgmJhnhhAXOxupDJxVQrJyhA3cSR"),
    ("Microservicio de Préstamos (prestamos/app.py)", "https://drive.google.com/open?id=1X8ihNob3Ze6tZhGPBXYAUgLLrZjWA4Nr"),
    ("Frontend web (frontend/index.html)", "https://drive.google.com/open?id=1THTAFXWevr--I6T0MzitGhaTGdJd8oKQ"),
    ("README del proyecto", "https://drive.google.com/open?id=1jUeuSQrkKH31gtqbGe0Q9buImNiaYWQ8"),
    ("Script de arranque (run_all.sh)", "https://drive.google.com/open?id=1sk-kY94YreIviWhJ-pWAbCdQw87-HsCT"),
    ("Dependencias (requirements.txt)", "https://drive.google.com/open?id=1-DskWWg__bFB-OamBras9rhLynzDnM6k"),
    ("Generador del informe (generar_informe.py)", "https://drive.google.com/open?id=12bYd5nCgXO3B9KQTK3NywjyYzIXS82ml"),
    ("Diagrama de arquitectura (diagrama_arquitectura.png)", "https://drive.google.com/open?id=1LQw8bPsfWU1ooLqWEnAjLFRw8O8J1KeG"),
    ("Generador del diagrama (generar_diagrama.py)", "https://drive.google.com/open?id=1OaTYcS29BgsFnpoPCtg_c1asvoCRqhxW"),
    ("Logotipo institucional (logo_utm.png)", "https://drive.google.com/open?id=1R7VkUGaEKxnJtqTRR-K_yrXm-VkRP2Ah"),
    ("Proyecto completo comprimido (ZIP)", "https://drive.google.com/open?id=1wlXL0zqr7SJWzVKSL9GLcGaF8slO-wjU"),
]


# Tabla de enlaces (Archivo / Enlace)
tab = doc.add_table(rows=1, cols=2)
tab.style = "Table Grid"
tab.alignment = WD_TABLE_ALIGNMENT.CENTER
cab = tab.rows[0].cells
for i, h in enumerate(["Archivo / recurso", "Enlace en Google Drive"]):
    cab[i].text = ""
    para = cab[i].paragraphs[0]
    para.paragraph_format.line_spacing = 1.0
    run = para.add_run(h)
    run.bold = True
    run.font.size = Pt(10)
    run.font.name = "Times New Roman"
    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    fondo_celda(cab[i], AZUL_HEX)

celda = tab.add_row().cells
celda[0].text = ""
pr = celda[0].paragraphs[0]
pr.paragraph_format.line_spacing = 1.0
r = pr.add_run("Carpeta completa del proyecto")
r.bold = True
r.font.size = Pt(10)
r.font.name = "Times New Roman"
celda[1].text = ""
pr2 = celda[1].paragraphs[0]
pr2.paragraph_format.line_spacing = 1.0
anadir_hipervinculo(pr2, ENLACE_CARPETA, ENLACE_CARPETA)

for nombre, url in ARCHIVOS_DRIVE:
    celda = tab.add_row().cells
    celda[0].text = ""
    pr = celda[0].paragraphs[0]
    pr.paragraph_format.line_spacing = 1.0
    r = pr.add_run(nombre)
    r.font.size = Pt(9)
    r.font.name = "Times New Roman"
    celda[1].text = ""
    pr2 = celda[1].paragraphs[0]
    pr2.paragraph_format.line_spacing = 1.0
    anadir_hipervinculo(pr2, url, url)

for fila in tab.rows:
    fila.cells[0].width = Cm(6.5)
    fila.cells[1].width = Cm(11)

doc.save(SALIDA_DOCX)
print("DOCX generado:", SALIDA_DOCX)
