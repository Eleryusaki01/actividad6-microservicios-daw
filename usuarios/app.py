"""
Microservicio de Usuarios (puerto 5001)
=======================================
Gestiona el registro y la consulta de usuarios de la biblioteca.
Cada microservicio tiene su propia base de datos independiente (usuarios.db).

Endpoints:
  GET  /api/usuarios          -> Lista todos los usuarios registrados.
  GET  /api/usuarios/<id>     -> Devuelve un usuario por id (lo usa Préstamos para validar).
  POST /api/usuarios          -> Registra un usuario nuevo.
"""

import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, request, jsonify, g

# Ruta absoluta de la base de datos propia de ESTE microservicio.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "usuarios.db")
PORT = int(os.environ.get("PORT", 5001))

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Utilidades de base de datos
# ---------------------------------------------------------------------------
def get_db():
    """Abre (una sola vez por petición) la conexión a usuarios.db."""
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
    """Crea la tabla usuarios si no existe (tabla independiente del servicio)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre     TEXT NOT NULL,
            email      TEXT NOT NULL UNIQUE,
            cedula     TEXT,
            creado_en  TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def fila_a_dict(fila):
    """Convierte una fila de SQLite en un diccionario serializable a JSON."""
    return {
        "id": fila["id"],
        "nombre": fila["nombre"],
        "email": fila["email"],
        "cedula": fila["cedula"],
        "creado_en": fila["creado_en"],
    }


# ---------------------------------------------------------------------------
# CORS: permite que el frontend (en otro origen/puerto) consuma esta API.
# ---------------------------------------------------------------------------
@app.after_request
def add_cors_headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


@app.route("/api/usuarios", methods=["OPTIONS"])
@app.route("/api/usuarios/<int:usuario_id>", methods=["OPTIONS"])
def preflight(usuario_id=None):
    """Responde las peticiones preflight de CORS del navegador."""
    return ("", 204)


# ---------------------------------------------------------------------------
# Endpoints de la API REST
# ---------------------------------------------------------------------------
@app.route("/api/usuarios", methods=["GET"])
def listar_usuarios():
    """GET /api/usuarios -> Consulta todos los usuarios registrados."""
    db = get_db()
    filas = db.execute("SELECT * FROM usuarios ORDER BY id ASC").fetchall()
    return jsonify([fila_a_dict(f) for f in filas]), 200


@app.route("/api/usuarios/<int:usuario_id>", methods=["GET"])
def obtener_usuario(usuario_id):
    """GET /api/usuarios/<id> -> Devuelve un usuario o 404 si no existe.
    Este endpoint es el que consulta el microservicio de Préstamos."""
    db = get_db()
    fila = db.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if fila is None:
        return jsonify({"error": "Usuario no encontrado"}), 404
    return jsonify(fila_a_dict(fila)), 200


@app.route("/api/usuarios", methods=["POST"])
def registrar_usuario():
    """POST /api/usuarios -> Registra un usuario nuevo.
    Body JSON esperado: {"nombre": "...", "email": "...", "cedula": "..."}"""
    datos = request.get_json(silent=True) or {}
    nombre = (datos.get("nombre") or "").strip()
    email = (datos.get("email") or "").strip().lower()
    cedula = (datos.get("cedula") or "").strip()

    # Validación básica de campos obligatorios.
    if not nombre or not email:
        return jsonify({"error": "Los campos 'nombre' y 'email' son obligatorios"}), 400

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO usuarios (nombre, email, cedula, creado_en) VALUES (?, ?, ?, ?)",
            (nombre, email, cedula, datetime.now(timezone.utc).isoformat()),
        )
        db.commit()
    except sqlite3.IntegrityError:
        # El email es UNIQUE: si se repite devolvemos 409 Conflict.
        return jsonify({"error": "Ya existe un usuario con ese email"}), 409

    fila = db.execute("SELECT * FROM usuarios WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return jsonify(fila_a_dict(fila)), 201


# ---------------------------------------------------------------------------
# Arranque del microservicio
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    # host 0.0.0.0 para permitir acceso desde otras interfaces de la red.
    app.run(host="0.0.0.0", port=PORT, debug=False)
