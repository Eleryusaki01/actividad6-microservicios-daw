"""
Microservicio de Préstamos (puerto 5003)
========================================
Registra préstamos y consulta el historial. Es el servicio que ORQUESTA la
comunicación entre microservicios: antes de registrar un préstamo valida por
HTTP que el usuario exista (Usuarios) y que el libro esté disponible (Libros).

Base de datos propia e independiente: prestamos.db.

Endpoints:
  GET  /api/prestamos                 -> Historial de préstamos.
  POST /api/prestamos                 -> Registra un préstamo (valida Usuarios y Libros).
  PUT  /api/prestamos/<id>/devolver   -> Marca un préstamo como devuelto y libera el libro.

Configuración (variables de entorno opcionales):
  USUARIOS_URL   (por defecto http://localhost:5001)
  LIBROS_URL     (por defecto http://localhost:5002)
"""

import os
import sqlite3
from datetime import datetime, timezone

import requests
from flask import Flask, request, jsonify, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "prestamos.db")
PORT = int(os.environ.get("PORT", 5003))

# URLs de los otros microservicios para la comunicación entre servicios.
USUARIOS_URL = os.environ.get("USUARIOS_URL", "http://localhost:5001")
LIBROS_URL = os.environ.get("LIBROS_URL", "http://localhost:5002")

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Utilidades de base de datos
# ---------------------------------------------------------------------------
def get_db():
    """Abre (una sola vez por petición) la conexión a prestamos.db."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    """Cierra la conexión al terminar cada petición."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Crea la tabla prestamos si no existe (tabla independiente del servicio)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS prestamos (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id       INTEGER NOT NULL,
            libro_id         INTEGER NOT NULL,
            fecha_prestamo   TEXT NOT NULL,
            fecha_devolucion TEXT,
            estado           TEXT NOT NULL DEFAULT 'activo'
        )
        """
    )
    conn.commit()
    conn.close()


def fila_a_dict(fila):
    """Convierte una fila de SQLite en un diccionario serializable a JSON."""
    return {
        "id": fila["id"],
        "usuario_id": fila["usuario_id"],
        "libro_id": fila["libro_id"],
        "fecha_prestamo": fila["fecha_prestamo"],
        "fecha_devolucion": fila["fecha_devolucion"],
        "estado": fila["estado"],
    }


# ---------------------------------------------------------------------------
# Comunicación entre microservicios (llamadas HTTP)
# ---------------------------------------------------------------------------
def obtener_usuario(usuario_id):
    """Consulta al microservicio de Usuarios si el usuario existe.
    Devuelve el dict del usuario o None si no existe (404)."""
    try:
        resp = requests.get(f"{USUARIOS_URL}/api/usuarios/{usuario_id}", timeout=5)
    except requests.RequestException:
        # Si el servicio no responde lanzamos una excepción para responder 503.
        raise ConnectionError("No se pudo conectar con el microservicio de Usuarios")
    if resp.status_code == 200:
        return resp.json()
    return None


def obtener_libro(libro_id):
    """Consulta al microservicio de Libros el estado de un libro.
    Devuelve el dict del libro o None si no existe (404)."""
    try:
        resp = requests.get(f"{LIBROS_URL}/api/libros/{libro_id}", timeout=5)
    except requests.RequestException:
        raise ConnectionError("No se pudo conectar con el microservicio de Libros")
    if resp.status_code == 200:
        return resp.json()
    return None


def cambiar_disponibilidad_libro(libro_id, disponible):
    """Pide al microservicio de Libros marcar un libro como disponible/no disponible."""
    try:
        resp = requests.put(
            f"{LIBROS_URL}/api/libros/{libro_id}/disponibilidad",
            json={"disponible": disponible},
            timeout=5,
        )
    except requests.RequestException:
        raise ConnectionError("No se pudo actualizar la disponibilidad en el microservicio de Libros")
    return resp.status_code == 200


# ---------------------------------------------------------------------------
# CORS: permite que el frontend consuma esta API.
# ---------------------------------------------------------------------------
@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/api/prestamos", methods=["OPTIONS"])
@app.route("/api/prestamos/<int:prestamo_id>/devolver", methods=["OPTIONS"])
def preflight(prestamo_id=None):
    """Responde las peticiones preflight de CORS del navegador."""
    return ("", 204)


# ---------------------------------------------------------------------------
# Endpoints de la API REST
# ---------------------------------------------------------------------------
@app.route("/api/prestamos", methods=["GET"])
def listar_prestamos():
    """GET /api/prestamos -> Consulta el historial de préstamos."""
    db = get_db()
    filas = db.execute("SELECT * FROM prestamos ORDER BY id DESC").fetchall()
    return jsonify([fila_a_dict(f) for f in filas]), 200


@app.route("/api/prestamos", methods=["POST"])
def registrar_prestamo():
    """POST /api/prestamos -> Registra un préstamo.
    Body JSON esperado: {"usuario_id": <int>, "libro_id": <int>}

    Flujo de comunicación entre servicios:
      1) Valida que el usuario exista -> GET Usuarios /api/usuarios/<id>
      2) Valida que el libro exista y esté disponible -> GET Libros /api/libros/<id>
      3) Reserva el libro -> PUT Libros /api/libros/<id>/disponibilidad {false}
      4) Inserta el préstamo en su propia base de datos.
    """
    datos = request.get_json(silent=True) or {}
    usuario_id = datos.get("usuario_id")
    libro_id = datos.get("libro_id")

    if usuario_id is None or libro_id is None:
        return jsonify({"error": "Los campos 'usuario_id' y 'libro_id' son obligatorios"}), 400
    try:
        usuario_id = int(usuario_id)
        libro_id = int(libro_id)
    except (TypeError, ValueError):
        return jsonify({"error": "'usuario_id' y 'libro_id' deben ser enteros"}), 400

    # (1) Validación contra el microservicio de Usuarios.
    try:
        usuario = obtener_usuario(usuario_id)
    except ConnectionError as e:
        return jsonify({"error": str(e)}), 503
    if usuario is None:
        return jsonify({"error": f"El usuario {usuario_id} no existe"}), 400

    # (2) Validación contra el microservicio de Libros.
    try:
        libro = obtener_libro(libro_id)
    except ConnectionError as e:
        return jsonify({"error": str(e)}), 503
    if libro is None:
        return jsonify({"error": f"El libro {libro_id} no existe"}), 400
    if not libro.get("disponible"):
        return jsonify({"error": f"El libro '{libro['titulo']}' no está disponible"}), 400

    # (3) Reservar el libro (marcarlo como no disponible).
    try:
        if not cambiar_disponibilidad_libro(libro_id, False):
            return jsonify({"error": "No se pudo actualizar la disponibilidad del libro"}), 502
    except ConnectionError as e:
        return jsonify({"error": str(e)}), 503

    # (4) Guardar el préstamo en la base de datos propia.
    db = get_db()
    cursor = db.execute(
        """INSERT INTO prestamos (usuario_id, libro_id, fecha_prestamo, estado)
           VALUES (?, ?, ?, 'activo')""",
        (usuario_id, libro_id, datetime.now(timezone.utc).isoformat()),
    )
    db.commit()
    fila = db.execute("SELECT * FROM prestamos WHERE id = ?", (cursor.lastrowid,)).fetchone()

    # Respuesta enriquecida con los datos obtenidos de los otros servicios.
    resultado = fila_a_dict(fila)
    resultado["usuario"] = {"id": usuario["id"], "nombre": usuario["nombre"], "email": usuario["email"]}
    resultado["libro"] = {"id": libro["id"], "titulo": libro["titulo"], "autor": libro["autor"]}
    return jsonify(resultado), 201


@app.route("/api/prestamos/<int:prestamo_id>/devolver", methods=["PUT"])
def devolver_prestamo(prestamo_id):
    """PUT /api/prestamos/<id>/devolver -> Registra la devolución del libro.
    Marca el préstamo como 'devuelto' y vuelve a poner el libro como disponible."""
    db = get_db()
    fila = db.execute("SELECT * FROM prestamos WHERE id = ?", (prestamo_id,)).fetchone()
    if fila is None:
        return jsonify({"error": "Préstamo no encontrado"}), 404
    if fila["estado"] == "devuelto":
        return jsonify({"error": "El préstamo ya fue devuelto"}), 400

    # Liberar el libro en el microservicio de Libros.
    try:
        cambiar_disponibilidad_libro(fila["libro_id"], True)
    except ConnectionError as e:
        return jsonify({"error": str(e)}), 503

    db.execute(
        "UPDATE prestamos SET estado = 'devuelto', fecha_devolucion = ? WHERE id = ?",
        (datetime.now(timezone.utc).isoformat(), prestamo_id),
    )
    db.commit()
    fila = db.execute("SELECT * FROM prestamos WHERE id = ?", (prestamo_id,)).fetchone()
    return jsonify(fila_a_dict(fila)), 200


# ---------------------------------------------------------------------------
# Arranque del microservicio
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=PORT, debug=False)
