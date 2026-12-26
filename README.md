# Actividad #6 — Aplicación Web con Arquitectura de Microservicios

**Materia:** Desarrollo de Aplicaciones Web
**Docente:** Manuel Geovanny Bravo Pico
**Estudiante:** Borys Alexy Panezo Guerrero
**Unidad:** 3 — Arquitectura de Microservicios
**Grupo Moodle:** APP_F

Aplicación web de gestión de una biblioteca implementada con **tres microservicios
independientes** (cada uno con su propia base de datos SQLite) y un **frontend web**
que consume sus APIs REST.

---

## Arquitectura

```
                    ┌─────────────────────────┐
                    │   Frontend Web (8080)   │
                    │   HTML + JavaScript     │
                    └───────────┬─────────────┘
        ┌───────────────────────┼───────────────────────┐
        │  fetch() APIs REST    │                       │
        ▼                       ▼                       ▼
┌───────────────┐      ┌───────────────┐      ┌──────────────────┐
│  Usuarios     │      │   Libros      │      │   Préstamos      │
│  :5001        │      │   :5002       │      │   :5003          │
│  usuarios.db  │      │   libros.db   │      │   prestamos.db   │
└───────┬───────┘      └───────▲───────┘      └────────┬─────────┘
        ▲                      │                       │
        └────────── HTTP ──────┴─────────── HTTP ───────┘
              Préstamos valida usuario (existe) y
              libro (disponible) vía HTTP antes de registrar
```

- **Usuarios** (`usuarios/app.py`, puerto 5001): base de datos `usuarios.db`.
- **Libros** (`libros/app.py`, puerto 5002): base de datos `libros.db`.
- **Préstamos** (`prestamos/app.py`, puerto 5003): base de datos `prestamos.db`.
- **Frontend** (`frontend/index.html`, puerto 8080): consume las tres APIs con `fetch()`.

## Comunicación entre servicios

Al registrar un préstamo, el microservicio de **Préstamos**:
1. Valida que el usuario exista: `GET http://localhost:5001/api/usuarios/<id>` → si no existe responde `400`.
2. Valida que el libro exista y esté disponible: `GET http://localhost:5002/api/libros/<id>` → si no está disponible responde `400`.
3. Reserva el libro: `PUT http://localhost:5002/api/libros/<id>/disponibilidad` con `{"disponible": false}`.
4. Inserta el préstamo en su propia base de datos.

Al devolver un préstamo, marca el estado como `devuelto` y vuelve a poner el libro como disponible.

## Endpoints (APIs REST)

### Usuarios (5001)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/usuarios` | Lista todos los usuarios |
| GET | `/api/usuarios/<id>` | Devuelve un usuario por id |
| POST | `/api/usuarios` | Registra un usuario (`nombre`, `email`, `cedula`) |

### Libros (5002)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/libros` | Lista todos los libros |
| GET | `/api/libros/disponibles` | Lista solo los libros disponibles |
| GET | `/api/libros/<id>` | Devuelve un libro por id |
| POST | `/api/libros` | Registra un libro (`titulo`, `autor`, `isbn`) |
| PUT | `/api/libros/<id>/disponibilidad` | Cambia la disponibilidad (`{"disponible": true/false}`) |

### Préstamos (5003)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/prestamos` | Historial de préstamos |
| POST | `/api/prestamos` | Registra un préstamo (`usuario_id`, `libro_id`) |
| PUT | `/api/prestamos/<id>/devolver` | Devuelve un libro y libera el ejemplar |

## Cómo ejecutar

```bash
# 1) Instalar dependencias (opcional si ya están Flask y requests)
pip install -r requirements.txt

# 2) Levantar los 3 microservicios y el frontend
./run_all.sh

# 3) Abrir en el navegador
#    http://localhost:8080
```

También se pueden iniciar por separado:

```bash
PORT=5001 python3 usuarios/app.py
PORT=5002 python3 libros/app.py
PORT=5003 python3 prestamos/app.py
python3 -m http.server 8080 --directory frontend
```

## Evidencias de prueba

La salida de las 16 pruebas funcionales (incluyendo validaciones cruzadas) está en
`evidencias/pruebas_api.txt`. El informe completo está en `informe/`.

## Tabla de aportes

| Integrante | Parte desarrollada |
|------------|-------------------|
| Borys Alexy Panezo Guerrero | Diseño de la arquitectura, los tres microservicios (Usuarios, Libros, Préstamos), frontend web, pruebas e informe. |
