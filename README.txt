CONTROL DE PANTALLAS - INSTALACIÓN CON XAMPP
==============================================

PASO 1 — Copiar la carpeta
---------------------------
Copia toda esta carpeta "inventario_pantallas" dentro de:
  Windows:  C:\xampp\htdocs\
  Mac:      /Applications/XAMPP/htdocs/
  Linux:    /opt/lampp/htdocs/

PASO 2 — Prender Apache y MySQL
---------------------------------
Abre el Panel de Control de XAMPP y dale "Start" a Apache y a MySQL.
Ambos deben quedar en verde.

PASO 3 — Crear la base de datos
----------------------------------
1. Ve a http://localhost/phpmyadmin
2. Clic en "Nueva" (New) en el menú de la izquierda.
3. Nombra la base de datos: inventario_pantallas
4. Clic en "Crear".
5. Con esa base de datos seleccionada, ve a la pestaña "SQL" arriba.
6. Abre el archivo sql/schema.sql (que viene en esta carpeta) con el Bloc
   de notas, copia TODO el contenido, y pégalo en el cuadro de texto.
7. Clic en "Continuar" / "Go". Esto crea las 5 tablas y carga tus 119
   pantallas, marcas y sectores iniciales.

PASO 4 — Crear el usuario administrador
------------------------------------------
1. Abre en el navegador: http://localhost/inventario_pantallas/api/setup_admin.php
2. Debe decir "Administrador creado correctamente" con el usuario y
   contraseña (INFOTEC01 / infotec123).
3. Por seguridad, después de esto puedes renombrar o borrar el archivo
   api/setup_admin.php (ya cumplió su función).

PASO 5 — Abrir el sistema
----------------------------
Ve a: http://localhost/inventario_pantallas/

Para que otros celulares en la misma red WiFi lo abran:
1. En la computadora servidor, busca su IP local (en Windows: abre CMD y
   escribe "ipconfig", busca "Dirección IPv4", algo como 192.168.1.XX).
2. Desde el celular, conectado a la MISMA red WiFi, abre en Chrome/Safari:
   http://192.168.1.XX/inventario_pantallas/
   (usa la IP real de tu computadora en vez de este ejemplo)

CAMBIAR LA CONTRASEÑA DE ADMINISTRADOR MÁS ADELANTE
------------------------------------------------------
La forma más simple es volver a correr setup_admin.php:
1. En phpMyAdmin, vacía la tabla usuarios_admin (pestaña "Vaciar" / Empty).
2. Edita api/setup_admin.php y cambia el valor de $usuario y $password
   por los que quieras.
3. Abre de nuevo http://localhost/inventario_pantallas/api/setup_admin.php
   en el navegador.

SI ALGO NO FUNCIONA
----------------------
- "Sin conexión con el servidor": revisa que Apache y MySQL estén en
  verde en el panel de XAMPP.
- Pantalla en blanco o error de PHP: revisa que copiaste la carpeta
  completa (con la subcarpeta "api") dentro de htdocs.
- Los celulares no conectan: revisa que estén en la MISMA red WiFi que
  la computadora, y que el firewall de Windows no esté bloqueando Apache
  (la primera vez que prendes Apache, Windows suele preguntar si permitir
  el acceso — dale "Permitir").
