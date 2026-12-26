"""
Microservicio de Libros (puerto 5002)
=====================================
Gestiona el registro de libros y la consulta de libros disponibles.
Base de datos propia e independiente: libros.db.

Endpoints:
  GET  /api/libros                    -> Lista todos los libros.
  GET  /api/libros/disponibles        -> Lista solo los libros con disponible = 1.
  GET  /api/libros/<id>               -> Devuelve un libro por id (lo usa Préstamos para validar).
  POST /api/libros                    -> Registra un libro nuevo.
  PUT  /api/libros/<id>/disponibilidad-> Cambia la disponibilidad de un libro (lo usa Préstamos).
"""

import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, request, jsonify, g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "libros.db")
PORT = int(os.environ.get("PORT", 5002))

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Utilidades de base de datos
# ---------------------------------------------------------------------------
def get_db():
    """Abre (una sola vez por petición) la conexión a libros.db."""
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
    """Crea la tabla libros si no existe (tabla independiente del servicio)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS libros (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo      TEXT NOT NULL,
            autor       TEXT NOT NULL,
            isbn        TEXT UNIQUE,
            disponible  INTEGER NOT NULL DEFAULT 1,
            creado_en   TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def fila_a_dict(fila):
    """Convierte una fila de SQLite en un diccionario JSON; 'disponible' como booleano."""
    return {
        "id": fila["id"],
        "titulo": fila["titulo"],
        "autor": fila["autor"],
        "isbn": fila["isbn"],
        "disponible": bool(fila["disponible"]),
        "creado_en": fila["creado_en"],
    }


# ---------------------------------------------------------------------------
# CORS: permite que el frontend y el servicio de Préstamos consuman la API.
# ---------------------------------------------------------------------------
@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/api/libros", methods=["OPTIONS"])
@app.route("/api/libros/<int:libro_id>", methods=["OPTIONS"])
@app.route("/api/libros/<int:libro_id>/disponibilidad", methods=["OPTIONS"])
def preflight(libro_id=None):
    """Responde las peticiones preflight de CORS del navegador."""
    return ("", 204)


# ---------------------------------------------------------------------------
# Endpoints de la API REST
# ---------------------------------------------------------------------------
@app.route("/api/libros", methods=["GET"])
def listar_libros():
    """GET /api/libros -> Consulta todos los libros registrados."""
    db = get_db()
    filas = db.execute("SELECT * FROM libros ORDER BY id ASC").fetchall()
    return jsonify([fila_a_dict(f) for f in filas]), 200


@app.route("/api/libros/disponibles", methods=["GET"])
def listar_disponibles():
    """GET /api/libros/disponibles -> Consulta solo los libros disponibles."""
    db = get_db()
    filas = db.execute("SELECT * FROM libros WHERE disponible = 1 ORDER BY id ASC").fetchall()
    return jsonify([fila_a_dict(f) for f in filas]), 200


@app.route("/api/libros/<int:libro_id>", methods=["GET"])
def obtener_libro(libro_id):
    """GET /api/libros/<id> -> Devuelve un libro o 404 si no existe.
    Lo consume el microservicio de Préstamos para validar disponibilidad."""
    db = get_db()
    fila = db.execute("SELECT * FROM libros WHERE id = ?", (libro_id,)).fetchone()
    if fila is None:
        return jsonify({"error": "Libro no encontrado"}), 404
    return jsonify(fila_a_dict(fila)), 200


@app.route("/api/libros", methods=["POST"])
def registrar_libro():
    """POST /api/libros -> Registra un libro nuevo (disponible por defecto).
    Body JSON esperado: {"titulo": "...", "autor": "...", "isbn": "..."}"""
    datos = request.get_json(silent=True) or {}
    titulo = (datos.get("titulo") or "").strip()
    autor = (datos.get("autor") or "").strip()
    isbn = (datos.get("isbn") or "").strip() or None

    if not titulo or not autor:
        return jsonify({"error": "Los campos 'titulo' y 'autor' son obligatorios"}), 400

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO libros (titulo, autor, isbn, disponible, creado_en) VALUES (?, ?, ?, 1, ?)",
            (titulo, autor, isbn, datetime.now(timezone.utc).isoformat()),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "Ya existe un libro con ese ISBN"}), 409

    fila = db.execute("SELECT * FROM libros WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(fila_a_dict(fila)), 201


@app.route("/api/libros/<int:libro_id>/disponibilidad", methods=["PUT"])
def cambiar_disponibilidad(libro_id):
    """PUT /api/libros/<id>/disponibilidad -> Actualiza disponible (true/false).
    Préstamos lo usa para marcar un libro como prestado o devuelto.
    Body JSON esperado: {"disponible": true|false}"""
    datos = request.get_json(silent=True) or {}
    if "disponible" not in datos:
        return jsonify({"error": "Falta el campo 'disponible'"}), 400
    disponible = 1 if datos.get("disponible") else 0

    db = get_db()
    fila = db.execute("SELECT * FROM libros WHERE id = ?", (libro_id,)).fetchone()
    if fila is None:
        return jsonify({"error": "Libro no encontrado"}), 404

    db.execute("UPDATE libros SET disponible = ? WHERE id = ?", (disponible, libro_id))
    db.commit()
    fila = db.execute("SELECT * FROM libros WHERE id = ?", (libro_id,)).fetchone()
    return jsonify(fila_a_dict(fila)), 200


# ---------------------------------------------------------------------------
# Arranque del microservicio
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=PORT, debug=False)
