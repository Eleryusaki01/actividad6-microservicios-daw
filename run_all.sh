#!/usr/bin/env bash
# Levanta los 3 microservicios y el frontend web.
# Uso:  ./run_all.sh
# Detener: Ctrl+C (mata todos los procesos hijos)

set -e
RAIZ="$(cd "$(dirname "$0")" && pwd)"

echo "Iniciando microservicio de Usuarios (5001)..."
PORT=5001 python3 "$RAIZ/usuarios/app.py" &
P1=$!

echo "Iniciando microservicio de Libros (5002)..."
PORT=5002 python3 "$RAIZ/libros/app.py" &
P2=$!

echo "Iniciando microservicio de Préstamos (5003)..."
PORT=5003 python3 "$RAIZ/prestamos/app.py" &
P3=$!

echo "Iniciando frontend web (8080)..."
python3 -m http.server 8080 --directory "$RAIZ/frontend" &
P4=$!

echo
echo "Listo. Abra en el navegador:  http://localhost:8080"
echo "APIs: Usuarios http://localhost:5001/api/usuarios"
echo "      Libros   http://localhost:5002/api/libros"
echo "      Préstamos http://localhost:5003/api/prestamos"
echo "Presione Ctrl+C para detener todo."

# Al salir (Ctrl+C) se detienen los 4 procesos.
trap "kill $P1 $P2 $P3 $P4 2>/dev/null" EXIT INT TERM
wait
