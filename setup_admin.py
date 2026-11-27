"""
Ejecutar UNA SOLA VEZ para crear el usuario administrador:
    python setup_admin.py
"""
import pymysql
from werkzeug.security import generate_password_hash

DB_CONFIG = dict(
    host='localhost',
    user='root',
    password='',  # la misma que pusiste en app.py
    database='inventario_pantallas',
    charset='utf8mb4',
)

USUARIO = 'INFOTEC01'
PASSWORD = 'infotec123'

conn = pymysql.connect(**DB_CONFIG)
try:
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM usuarios_admin")
        (total,) = cur.fetchone()

        if total > 0:
            print("Ya existe al menos un administrador. No se creó ninguno nuevo.")
            print("Si quieres cambiar la contraseña, vacía la tabla usuarios_admin en phpMyAdmin")
            print("y vuelve a correr este script.")
        else:
            hash_ = generate_password_hash(PASSWORD)
            cur.execute(
                "INSERT INTO usuarios_admin (usuario, password_hash) VALUES (%s, %s)",
                (USUARIO, hash_)
            )
            conn.commit()
            print("Administrador creado correctamente.")
            print(f"Usuario: {USUARIO}")
            print(f"Contraseña: {PASSWORD}")
finally:
    conn.close()
