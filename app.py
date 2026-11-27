from flask import Flask, jsonify, request, session
import pymysql
import pymysql.cursors
from werkzeug.security import check_password_hash

app = Flask(__name__, static_folder='public', static_url_path='')

# IMPORTANTE: cambia esta clave por una tuya, larga y secreta, antes de usar en producción
app.secret_key = 'cambia-esta-clave-infotec-2026-por-una-propia'

DB_CONFIG = dict(
    host='localhost',
    user='root',
    password='',  # pon aquí tu contraseña de MySQL si le pusiste una
    database='inventario_pantallas',
    charset='utf8mb4',
    cursorclass=pymysql.cursors.DictCursor,
)


def get_db():
    return pymysql.connect(**DB_CONFIG)


def to_str(dt):
    return dt.strftime('%Y-%m-%d %H:%M:%S') if dt else None


@app.route('/')
def index():
    return app.send_static_file('index.html')


@app.route('/api/data')
def data():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM pantallas ORDER BY sector, marca, modelo")
            pantallas = cur.fetchall()
            cur.execute("SELECT * FROM movimientos ORDER BY fecha DESC")
            movimientos = cur.fetchall()
            cur.execute("SELECT nombre FROM marcas ORDER BY nombre")
            marcas = [r['nombre'] for r in cur.fetchall()]
            cur.execute("SELECT nombre FROM sectores ORDER BY nombre")
            sectores = [r['nombre'] for r in cur.fetchall()]

        for p in pantallas:
            p['fecha_ingreso'] = to_str(p.get('fecha_ingreso'))
            p['fecha_venta'] = to_str(p.get('fecha_venta'))
            if p.get('precio') is not None:
                p['precio'] = float(p['precio'])
        for m in movimientos:
            m['fecha'] = to_str(m.get('fecha'))

        return jsonify({
            'pantallas': pantallas,
            'movimientos': movimientos,
            'marcas': marcas,
            'sectores': sectores,
            'isAdmin': bool(session.get('is_admin')),
        })
    finally:
        conn.close()


@app.route('/api/login', methods=['POST'])
def login():
    body = request.get_json(force=True, silent=True) or {}
    usuario = (body.get('usuario') or '').strip()
    password = body.get('password') or ''
    if not usuario or not password:
        return jsonify({'ok': False, 'error': 'Completa usuario y contraseña.'})

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM usuarios_admin WHERE usuario=%s", (usuario,))
            admin = cur.fetchone()
        if admin and check_password_hash(admin['password_hash'], password):
            session['is_admin'] = True
            session['admin_usuario'] = admin['usuario']
            return jsonify({'ok': True})
        return jsonify({'ok': False, 'error': 'Usuario o contraseña incorrectos.'})
    finally:
        conn.close()


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'ok': True})


def es_admin():
    return bool(session.get('is_admin'))


ACCIONES_ADMIN = {
    'agregar_pantalla', 'editar_pantalla', 'eliminar_pantalla',
    'cancelar_venta', 'agregar_marca', 'agregar_sector',
}


@app.route('/api/action', methods=['POST'])
def action():
    body = request.get_json(force=True, silent=True) or {}
    accion = body.get('accion', '')

    if accion in ACCIONES_ADMIN and not es_admin():
        return jsonify({'ok': False, 'error': 'Necesitas iniciar sesión como administrador para hacer esto.'}), 403

    conn = get_db()
    try:
        cur = conn.cursor()

        if accion == 'preparar':
            id_ = int(body.get('id', 0))
            cur.execute("UPDATE pantallas SET estado='en_proceso' WHERE id=%s AND estado='disponible'", (id_,))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'cancelar_proceso':
            id_ = int(body.get('id', 0))
            cur.execute("UPDATE pantallas SET estado='disponible' WHERE id=%s AND estado='en_proceso'", (id_,))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'vender':
            id_ = int(body.get('id', 0))
            cur.execute("SELECT * FROM pantallas WHERE id=%s", (id_,))
            item = cur.fetchone()
            if not item:
                return jsonify({'ok': False, 'error': 'No existe esa pantalla.'})
            cur.execute("UPDATE pantallas SET estado='vendido', fecha_venta=NOW() WHERE id=%s", (id_,))
            cur.execute(
                "INSERT INTO movimientos (pantalla_id, tipo, sector, marca, modelo, tipo_pantalla, fecha) "
                "VALUES (%s,'venta',%s,%s,%s,%s,NOW())",
                (id_, item['sector'], item['marca'], item['modelo'], item['tipo']))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'agregar_pantalla':
            sector = (body.get('sector') or '').strip()
            marca = (body.get('marca') or '').strip()
            modelo = (body.get('modelo') or '').strip()
            tipo = (body.get('tipo') or '').strip()
            precio_raw = body.get('precio')
            precio = float(precio_raw) if precio_raw not in (None, '') else None
            cantidad = max(1, int(body.get('cantidad') or 1))

            if not sector or not marca or not modelo:
                return jsonify({'ok': False, 'error': 'Sector, marca y modelo son obligatorios.'})

            for _ in range(cantidad):
                cur.execute(
                    "INSERT INTO pantallas (sector, marca, modelo, tipo, estado, fecha_ingreso, precio) "
                    "VALUES (%s,%s,%s,%s,'disponible',NOW(),%s)",
                    (sector, marca, modelo, tipo, precio))
                nuevo_id = cur.lastrowid
                cur.execute(
                    "INSERT INTO movimientos (pantalla_id, tipo, sector, marca, modelo, tipo_pantalla, fecha) "
                    "VALUES (%s,'entrada',%s,%s,%s,%s,NOW())",
                    (nuevo_id, sector, marca, modelo, tipo))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'editar_pantalla':
            id_ = int(body.get('id', 0))
            sector = (body.get('sector') or '').strip()
            marca = (body.get('marca') or '').strip()
            modelo = (body.get('modelo') or '').strip()
            tipo = (body.get('tipo') or '').strip()
            precio_raw = body.get('precio')
            precio = float(precio_raw) if precio_raw not in (None, '') else None
            cur.execute(
                "UPDATE pantallas SET sector=%s, marca=%s, modelo=%s, tipo=%s, precio=%s WHERE id=%s",
                (sector, marca, modelo, tipo, precio, id_))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'eliminar_pantalla':
            id_ = int(body.get('id', 0))
            cur.execute("DELETE FROM pantallas WHERE id=%s", (id_,))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'cancelar_venta':
            id_ = int(body.get('id', 0))
            cur.execute("SELECT * FROM pantallas WHERE id=%s", (id_,))
            item = cur.fetchone()
            if not item:
                return jsonify({'ok': False, 'error': 'No existe esa pantalla.'})
            cur.execute("UPDATE pantallas SET estado='disponible', fecha_venta=NULL WHERE id=%s", (id_,))
            cur.execute(
                "INSERT INTO movimientos (pantalla_id, tipo, sector, marca, modelo, tipo_pantalla, fecha) "
                "VALUES (%s,'cancelacion',%s,%s,%s,%s,NOW())",
                (id_, item['sector'], item['marca'], item['modelo'], item['tipo']))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'agregar_marca':
            nombre = (body.get('nombre') or '').strip()
            if not nombre:
                return jsonify({'ok': False, 'error': 'Escribe un nombre de marca.'})
            cur.execute("SELECT id FROM marcas WHERE LOWER(nombre)=LOWER(%s)", (nombre,))
            if cur.fetchone():
                return jsonify({'ok': False, 'error': 'Esa marca ya existe.'})
            cur.execute("INSERT INTO marcas (nombre) VALUES (%s)", (nombre,))
            conn.commit()
            return jsonify({'ok': True})

        if accion == 'agregar_sector':
            nombre = (body.get('nombre') or '').strip()
            if not nombre:
                return jsonify({'ok': False, 'error': 'Escribe un nombre de sector.'})
            cur.execute("SELECT id FROM sectores WHERE LOWER(nombre)=LOWER(%s)", (nombre,))
            if cur.fetchone():
                return jsonify({'ok': False, 'error': 'Ese sector ya existe.'})
            cur.execute("INSERT INTO sectores (nombre) VALUES (%s)", (nombre,))
            conn.commit()
            return jsonify({'ok': True})

        return jsonify({'ok': False, 'error': 'Acción no reconocida.'}), 400
    finally:
        conn.close()


if __name__ == '__main__':
    # Para desarrollo/pruebas. Para uso real, correr con waitress (ver README).
    app.run(host='0.0.0.0', port=5000, debug=True)
