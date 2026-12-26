"""
Genera la imagen del diagrama de arquitectura de microservicios
usando la paleta de colores del escudo de la UTM.
Salida: evidencias/diagrama_arquitectura.png
"""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.path import Path

BASE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(BASE)
SALIDA = os.path.join(RAIZ, "evidencias", "diagrama_arquitectura.png")

# Paleta tomada del escudo de la UTM
AZUL = "#0090D0"
VERDE = "#109040"
AMARILLO = "#F2C81A"
ROJO = "#D02020"
GRIS = "#333333"
VINO = "#8a1414"

fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200)
ax.set_xlim(0, 100)
ax.set_ylim(24, 100)
ax.axis("off")


def caja(x, y, w, h, color, titulo, subtitulo, color_texto="white"):
    """Dibuja una caja redondeada con titulo y subtitulo centrados."""
    parche = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.4,rounding_size=2.2",
        linewidth=2.5, edgecolor=color, facecolor=color, zorder=2,
    )
    ax.add_patch(parche)
    ax.text(x, y + h * 0.15, titulo, ha="center", va="center",
            fontsize=14, fontweight="bold", color=color_texto, zorder=3)
    ax.text(x, y - h * 0.20, subtitulo, ha="center", va="center",
            fontsize=10.5, color=color_texto, zorder=3)


def flecha_recta(x1, y1, x2, y2, color=GRIS, etiqueta=None, pos=None):
    """Flecha recta con punta."""
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="->", mutation_scale=20,
        linewidth=2.2, color=color, zorder=1,
    )
    ax.add_patch(arr)
    if etiqueta:
        ax.text(pos[0], pos[1], etiqueta, ha="center", va="center", fontsize=9.5,
                color=color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.95),
                zorder=4)


def flecha_escuadra(x_origen, y_origen, y_ruta, x_destino, y_destino,
                    color=VINO, etiqueta=None, pos=None):
    """Flecha con recorrido en escuadra: baja, cruza y sube al destino."""
    vertices = [(x_origen, y_origen), (x_origen, y_ruta),
                (x_destino, y_ruta), (x_destino, y_destino)]
    codigos = [Path.MOVETO, Path.LINETO, Path.LINETO, Path.LINETO]
    arr = FancyArrowPatch(
        path=Path(vertices, codigos), arrowstyle="->", mutation_scale=20,
        linewidth=2.2, color=color, zorder=1, joinstyle="miter",
    )
    ax.add_patch(arr)
    if etiqueta:
        ax.text(pos[0], pos[1], etiqueta, ha="center", va="center", fontsize=9.5,
                color=color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.95),
                zorder=4)


# ------------------------- Titulo -------------------------
ax.text(50, 97, "Arquitectura de microservicios — Biblioteca",
        ha="center", va="center", fontsize=16, fontweight="bold", color="#1a1a1a")

# ------------------------- Cajas -------------------------
# Frontend (arriba, centrado)
caja(50, 86, 40, 15, AMARILLO, "Frontend Web (puerto 8080)",
     "HTML + JavaScript (fetch)", color_texto="#1a1a1a")

# Tres microservicios (fila central)
caja(17, 56, 26, 20, AZUL, "Usuarios", ":5001\nBD: usuarios.db")
caja(50, 56, 26, 20, VERDE, "Libros", ":5002\nBD: libros.db")
caja(83, 56, 26, 20, ROJO, "Préstamos", ":5003\nBD: prestamos.db")

# ------------------------- Frontend -> servicios -------------------------
flecha_recta(42, 78, 20, 66.5, color=GRIS, etiqueta="APIs REST (fetch)", pos=(28, 74))
flecha_recta(50, 78, 50, 66.5, color=GRIS)
flecha_recta(58, 78, 80, 66.5, color=GRIS)

# ------------------------- Comunicación entre servicios -------------------------
# Préstamos -> Libros (valida disponibilidad), cajas adyacentes
flecha_recta(70, 56, 63.5, 56, color=VINO, etiqueta="HTTP", pos=(66.7, 59.5))

# Préstamos -> Usuarios (valida existencia) por debajo de las cajas
flecha_escuadra(83, 46, 38, 17, 46, color=VINO,
                etiqueta="HTTP: valida que el usuario exista y el libro esté disponible",
                pos=(50, 34.5))

plt.tight_layout()
os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
plt.savefig(SALIDA, bbox_inches="tight", facecolor="white")
print("Diagrama generado:", SALIDA)
